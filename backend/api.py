"""
api.py — FastAPI REST API server for the ApplyBot web portal
Run: uvicorn api:app --reload --port 8000
"""
import asyncio
import json
from pathlib import Path
from fastapi import FastAPI, BackgroundTasks, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from loguru import logger
import aiofiles

from utils.helpers import load_profile, save_profile, load_applications, get_stats
from utils.resume_parser import parse_resume

app = FastAPI(title="ApplyBot API", version="1.0.0")

# Allow React frontend to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_DIR = Path(__file__).parent / "data"
RESUME_DIR = DATA_DIR / "resumes"
RESUME_DIR.mkdir(exist_ok=True)

# Track running bot tasks
bot_status = {"running": False, "platform": None, "applied": 0, "message": "Idle"}


# ── Models ─────────────────────────────────────────────────────
class ProfileUpdate(BaseModel):
    data: dict


class FilterUpdate(BaseModel):
    filters: dict


# ── Profile Endpoints ──────────────────────────────────────────
@app.get("/api/profile")
def get_profile():
    return load_profile()


@app.put("/api/profile")
def update_profile(body: ProfileUpdate):
    save_profile(body.data)
    return {"success": True, "message": "Profile saved"}


# ── Resume Endpoints ───────────────────────────────────────────
@app.post("/api/resume/upload")
async def upload_resume(file: UploadFile = File(...)):
    if not file.filename.endswith((".pdf", ".docx", ".doc")):
        raise HTTPException(400, "Only PDF and DOCX files supported")

    save_path = RESUME_DIR / file.filename
    async with aiofiles.open(save_path, "wb") as f:
        content = await file.read()
        await f.write(content)

    # Update profile resume path
    profile = load_profile()
    profile["resume_path"] = str(save_path)
    save_profile(profile)

    # Parse resume
    parsed = parse_resume(str(save_path))
    return {
        "success": True,
        "filename": file.filename,
        "size_kb": round(len(content) / 1024, 1),
        "parsed": parsed
    }


# ── Applications / Tracker ─────────────────────────────────────
@app.get("/api/applications")
def get_applications():
    return load_applications()


@app.get("/api/stats")
def get_application_stats():
    return get_stats()


# ── Bot Control Endpoints ──────────────────────────────────────
@app.get("/api/bot/status")
def get_bot_status():
    return bot_status


@app.post("/api/bot/start")
async def start_bot(background_tasks: BackgroundTasks, platforms: list[str] = None):
    if bot_status["running"]:
        return {"success": False, "message": "Bot is already running"}

    if not platforms:
        profile = load_profile()
        platforms = [p for p, enabled in profile["platforms"].items() if enabled]

    background_tasks.add_task(run_bots, platforms)
    return {"success": True, "message": f"Bot started for: {', '.join(platforms)}"}


@app.post("/api/bot/stop")
def stop_bot():
    bot_status["running"] = False
    bot_status["message"] = "Stopped by user"
    return {"success": True}


async def run_bots(platforms: list[str]):
    """Run all selected platform bots sequentially."""
    from utils.helpers import load_profile
    profile = load_profile()
    max_per_platform = profile["filters"]["max_applications_per_day"] // len(platforms)

    bot_status["running"] = True
    bot_status["applied"] = 0
    total = 0

    try:
        if "linkedin" in platforms:
            bot_status["platform"] = "LinkedIn"
            bot_status["message"] = "Running LinkedIn bot..."
            from automations.linkedin_bot import LinkedInBot
            bot = LinkedInBot(profile)
            count = await bot.run(max_apps=max_per_platform)
            total += count
            bot_status["applied"] = total

        if "naukri" in platforms and bot_status["running"]:
            bot_status["platform"] = "Naukri"
            bot_status["message"] = "Running Naukri bot..."
            from automations.naukri_bot import NaukriBot
            bot = NaukriBot(profile)
            count = await bot.run(max_apps=max_per_platform)
            total += count
            bot_status["applied"] = total

        if "indeed" in platforms and bot_status["running"]:
            bot_status["platform"] = "Indeed"
            bot_status["message"] = "Running Indeed bot..."
            from automations.indeed_bot import IndeedBot
            bot = IndeedBot(profile)
            count = await bot.run(max_apps=max_per_platform)
            total += count
            bot_status["applied"] = total

    except Exception as e:
        logger.error(f"Bot run error: {e}")
        bot_status["message"] = f"Error: {str(e)}"
    finally:
        bot_status["running"] = False
        bot_status["platform"] = None
        bot_status["message"] = f"Completed. {total} applications submitted."
        logger.success(f"🏁 All bots done. Total applied: {total}")


# ── Health Check ───────────────────────────────────────────────
@app.get("/api/health")
def health():
    return {"status": "ok", "version": "1.0.0"}


# ── Export Endpoints ───────────────────────────────────────────
@app.get("/api/export/csv")
def export_csv():
    from fastapi.responses import FileResponse
    from utils.export import export_csv as do_export
    path = do_export()
    if not path:
        raise HTTPException(404, "No applications to export")
    return FileResponse(path, media_type="text/csv", filename="applications.csv")


@app.get("/api/export/xlsx")
def export_xlsx():
    from fastapi.responses import FileResponse
    from utils.export import export_excel as do_export
    path = do_export()
    if not path:
        raise HTTPException(404, "No applications to export or openpyxl not installed")
    return FileResponse(path, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        filename="applications.xlsx")


@app.delete("/api/applications/clear")
def clear_applications():
    import json
    with open(DATA_DIR / "applications.json", "w") as f:
        json.dump([], f)
    return {"success": True, "message": "Application history cleared"}

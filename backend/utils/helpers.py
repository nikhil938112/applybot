"""
utils/helpers.py — Profile loader, application tracker, logging setup
"""
import json
import random
import asyncio
from pathlib import Path
from datetime import datetime, timedelta
from loguru import logger
import sys

# ── Logging setup ──────────────────────────────────────────────
logger.remove()
logger.add(
    sys.stdout,
    colorize=True,
    format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{message}</cyan>",
    level="INFO"
)
logger.add(
    "logs/applybot_{time:YYYY-MM-DD}.log",
    rotation="1 day",
    retention="30 days",
    level="DEBUG"
)

DATA_DIR = Path(__file__).parent.parent / "data"
PROFILE_FILE = DATA_DIR / "profile.json"
APPS_FILE = DATA_DIR / "applications.json"


# ── Profile ────────────────────────────────────────────────────
def load_profile() -> dict:
    with open(PROFILE_FILE, "r") as f:
        return json.load(f)


def save_profile(profile: dict):
    with open(PROFILE_FILE, "w") as f:
        json.dump(profile, f, indent=2)


# ── Application Tracker ────────────────────────────────────────
def load_applications() -> list:
    if not APPS_FILE.exists():
        return []
    with open(APPS_FILE, "r") as f:
        return json.load(f)


def save_application(record: dict):
    """Append a new application record to the log."""
    apps = load_applications()
    record["timestamp"] = datetime.now().isoformat()
    apps.append(record)
    with open(APPS_FILE, "w") as f:
        json.dump(apps, f, indent=2)
    logger.info(f"📝 Logged: {record['title']} @ {record['company']} [{record['status']}]")


def already_applied(company: str, title: str, days: int = 90) -> bool:
    """Return True if we applied to this company/role within `days` days."""
    apps = load_applications()
    cutoff = datetime.now() - timedelta(days=days)
    for app in apps:
        if (app.get("company", "").lower() == company.lower() and
                app.get("status") == "applied"):
            ts = datetime.fromisoformat(app["timestamp"])
            if ts > cutoff:
                return True
    return False


def get_stats() -> dict:
    apps = load_applications()
    total = len([a for a in apps if a["status"] == "applied"])
    skipped = len([a for a in apps if a["status"] == "skipped"])
    by_platform = {}
    for a in apps:
        p = a.get("platform", "unknown")
        by_platform[p] = by_platform.get(p, 0) + (1 if a["status"] == "applied" else 0)
    return {
        "total_applied": total,
        "total_skipped": skipped,
        "by_platform": by_platform,
        "recent": apps[-10:][::-1]
    }


# ── Human-like delays ──────────────────────────────────────────
async def human_delay(min_s: float = 1.5, max_s: float = 4.0):
    """Wait a random human-like amount of time."""
    delay = random.uniform(min_s, max_s)
    await asyncio.sleep(delay)


async def type_like_human(page, selector: str, text: str):
    """Type text character by character with random delays."""
    await page.click(selector)
    await page.fill(selector, "")
    for char in text:
        await page.type(selector, char, delay=random.randint(40, 120))
    await human_delay(0.3, 0.8)


# ── Match scoring ──────────────────────────────────────────────
def compute_match_score(job: dict, profile: dict) -> int:
    """
    Simple keyword-based match score between job description and profile.
    Returns 0–100.
    """
    skills = [s.lower() for s in profile.get("skills", [])]
    description = (job.get("description", "") + " " + job.get("title", "")).lower()
    
    matched = sum(1 for skill in skills if skill in description)
    title_match = any(
        t.lower() in job.get("title", "").lower()
        for t in profile["filters"]["job_titles"]
    )
    
    base_score = min(int((matched / max(len(skills), 1)) * 80), 80)
    title_bonus = 15 if title_match else 0
    location_bonus = 5 if any(
        loc.lower() in job.get("location", "").lower()
        for loc in profile["filters"]["locations"]
    ) else 0
    
    return min(base_score + title_bonus + location_bonus, 100)

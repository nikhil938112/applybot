"""
tests/test_setup.py — Validate your ApplyBot setup before running the real bot.
Run: python tests/test_setup.py

Checks:
  1. profile.json is valid
  2. .env file exists and has required keys
  3. Resume file found
  4. Match scoring works
  5. Cover letter template renders
  6. Duplicate detection works
  7. API server responds (if running)
"""
import sys
import os
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

OK   = "✅"
WARN = "⚠️ "
FAIL = "❌"
INFO = "ℹ️ "


def section(title: str):
    print(f"\n{'─'*50}")
    print(f"  {title}")
    print('─'*50)


def check(label: str, passed: bool, detail: str = "", warn_only: bool = False):
    icon = OK if passed else (WARN if warn_only else FAIL)
    status = "PASS" if passed else ("WARN" if warn_only else "FAIL")
    print(f"  {icon}  [{status}]  {label}")
    if detail:
        print(f"         {INFO} {detail}")
    return passed


failures = 0
warnings = 0


# ── 1. Profile ─────────────────────────────────────────────────
section("1. Profile Configuration (backend/data/profile.json)")

try:
    from utils.helpers import load_profile
    profile = load_profile()

    check("Profile file exists and is valid JSON", True)
    check("Personal name set",    bool(profile.get("personal", {}).get("full_name")),
          detail=profile.get("personal", {}).get("full_name", "NOT SET"))
    check("Email set",            bool(profile.get("personal", {}).get("email")))
    check("Skills list not empty", len(profile.get("skills", [])) > 0,
          detail=f"{len(profile.get('skills', []))} skills found")
    check("Job title filters set", len(profile.get("filters", {}).get("job_titles", [])) > 0)
    check("Locations set",         len(profile.get("filters", {}).get("locations", [])) > 0)

    min_score = profile.get("filters", {}).get("min_match_score", 0)
    score_ok = 50 <= min_score <= 95
    if not score_ok:
        warnings += 1
    check(f"Min match score sensible ({min_score}%)", score_ok,
          detail="Recommend 70–85%", warn_only=not score_ok)

except Exception as e:
    print(f"  {FAIL}  [FAIL]  Could not load profile.json: {e}")
    failures += 1


# ── 2. Environment (.env) ──────────────────────────────────────
section("2. Environment Variables (.env)")

from dotenv import load_dotenv
load_dotenv()

env_path = Path(__file__).parent.parent / ".env"
env_exists = env_path.exists()
check(".env file exists", env_exists,
      detail="Copy .env.example to .env and fill in credentials" if not env_exists else "")

required_keys = {
    "ANTHROPIC_API_KEY": ("AI cover letters", True),
    "LINKEDIN_EMAIL":    ("LinkedIn login",   True),
    "LINKEDIN_PASSWORD": ("LinkedIn login",   True),
    "NAUKRI_EMAIL":      ("Naukri login",     True),
    "NAUKRI_PASSWORD":   ("Naukri login",     True),
    "INDEED_EMAIL":      ("Indeed login",     False),
    "INDEED_PASSWORD":   ("Indeed login",     False),
}

for key, (purpose, required) in required_keys.items():
    val = os.getenv(key, "")
    is_placeholder = val in ("", "sk-ant-your-key-here", "your@email.com", "your_password")
    ok = bool(val) and not is_placeholder
    if not ok:
        if required:
            failures += 1
        else:
            warnings += 1
    check(f"{key} ({purpose})", ok,
          detail="Still set to placeholder value" if is_placeholder else "",
          warn_only=not required)


# ── 3. Resume ──────────────────────────────────────────────────
section("3. Resume File")

try:
    profile = json.loads((Path(__file__).parent.parent / "data" / "profile.json").read_text())
    resume_path = Path(__file__).parent.parent / "data" / "resume.pdf"
    resume_exists = resume_path.exists()

    if not resume_exists:
        # Check for any PDF in data/resumes/
        resumes_dir = Path(__file__).parent.parent / "data" / "resumes"
        any_resume = list(resumes_dir.glob("*.pdf")) + list(resumes_dir.glob("*.docx")) if resumes_dir.exists() else []
        resume_exists = len(any_resume) > 0
        if resume_exists:
            resume_path = any_resume[0]

    check("Resume file found", resume_exists,
          detail=str(resume_path) if resume_exists else "Place your resume.pdf in backend/data/",
          warn_only=not resume_exists)

    if resume_exists:
        warnings += 0 if resume_exists else 1
        size_kb = resume_path.stat().st_size / 1024
        check(f"Resume size OK ({size_kb:.0f} KB)", size_kb < 5120,
              detail="Must be under 5MB")
except Exception as e:
    print(f"  {WARN}  [WARN]  Resume check error: {e}")
    warnings += 1


# ── 4. Match Scoring ───────────────────────────────────────────
section("4. Match Scoring Engine")

try:
    from utils.helpers import compute_match_score, load_profile
    profile = load_profile()

    test_jobs = [
        {"title": "Senior Python Developer", "company": "Razorpay", "location": "Hyderabad",
         "description": "Python, Django, REST APIs, AWS, Docker experience required"},
        {"title": "React Frontend Engineer", "company": "Swiggy", "location": "Bangalore",
         "description": "React, JavaScript, TypeScript, Node.js required"},
        {"title": "SAP Consultant", "company": "IBM", "location": "Pune",
         "description": "SAP ABAP, HANA, Fiori experience required"},
    ]

    scores = [compute_match_score(j, profile) for j in test_jobs]
    check("Python/Backend job scores high",  scores[0] >= 60, detail=f"Score: {scores[0]}%")
    check("React/Frontend job scores medium", scores[1] >= 50, detail=f"Score: {scores[1]}%")
    check("Unrelated job scores low",         scores[2] < 60, detail=f"Score: {scores[2]}%")

except Exception as e:
    print(f"  {FAIL}  [FAIL]  Match scoring error: {e}")
    failures += 1


# ── 5. Cover Letter ────────────────────────────────────────────
section("5. Cover Letter Generation")

try:
    from utils.cover_letter import _template_cover_letter
    from utils.helpers import load_profile
    profile = load_profile()

    test_job = {"title": "SDE-2", "company": "Razorpay", "work_mode": "Hybrid"}
    letter = _template_cover_letter(test_job, profile)

    check("Cover letter generates without error", bool(letter))
    check("Role placeholder filled",    "SDE-2"    in letter, detail=f"Found: {'SDE-2' in letter}")
    check("Company placeholder filled", "Razorpay" in letter, detail=f"Found: {'Razorpay' in letter}")
    check("Letter is reasonable length", 50 < len(letter) < 2000, detail=f"{len(letter)} characters")

    api_key = os.getenv("ANTHROPIC_API_KEY", "")
    ai_available = bool(api_key) and api_key != "sk-ant-your-key-here"
    check("Anthropic API key set (for AI letters)", ai_available,
          detail="Will use template fallback without key", warn_only=True)
    if not ai_available:
        warnings += 1

except Exception as e:
    print(f"  {FAIL}  [FAIL]  Cover letter error: {e}")
    failures += 1


# ── 6. Duplicate Detection ─────────────────────────────────────
section("6. Duplicate Detection")

try:
    from utils.helpers import already_applied, save_application, load_applications
    import tempfile, json
    from unittest.mock import patch
    from datetime import datetime

    # Test with a fresh in-memory list
    mock_apps = [
        {"company": "TestCorp", "title": "SDE", "status": "applied",
         "timestamp": datetime.now().isoformat()}
    ]

    with patch("utils.helpers.load_applications", return_value=mock_apps):
        dup = already_applied("TestCorp", "SDE", days=90)
        not_dup = already_applied("OtherCorp", "SDE", days=90)

    check("Detects duplicate application", dup)
    check("Allows new company application", not not_dup)

except Exception as e:
    print(f"  {FAIL}  [FAIL]  Duplicate detection error: {e}")
    failures += 1


# ── 7. API Server ──────────────────────────────────────────────
section("7. API Server (optional — only if already running)")

try:
    import httpx
    resp = httpx.get("http://localhost:8000/api/health", timeout=2)
    api_ok = resp.status_code == 200
    check("API server responding at localhost:8000", api_ok,
          detail="Start with: python main.py --api", warn_only=True)
    if not api_ok:
        warnings += 1
except Exception:
    check("API server responding at localhost:8000", False,
          detail="Not running — start with: python main.py --api", warn_only=True)
    warnings += 1


# ── Summary ────────────────────────────────────────────────────
section("SUMMARY")
total = failures + warnings
if failures == 0 and warnings == 0:
    print(f"  {OK}  All checks passed! You're ready to run ApplyBot.")
    print(f"\n  Run:  python main.py --dry-run   (to test without applying)")
    print(f"  Run:  python main.py             (to start applying)\n")
elif failures == 0:
    print(f"  {WARN}  {warnings} warning(s). Bot will run but some features may be limited.")
    print(f"\n  Run:  python main.py --dry-run   (to test)\n")
else:
    print(f"  {FAIL}  {failures} failure(s), {warnings} warning(s). Fix issues above before running.")
    print(f"\n  See docs/SETUP.md for help.\n")

sys.exit(0 if failures == 0 else 1)

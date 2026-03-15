"""
tests/test_dry_run.py — Simulate the full bot flow without submitting any applications.
Tests login, job search, and match scoring against live sites.

Run: python tests/test_dry_run.py
"""
import asyncio
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
from loguru import logger
from utils.helpers import load_profile, compute_match_score
from utils.cover_letter import generate_cover_letter

load_dotenv()


async def dry_run_linkedin(profile: dict):
    """Test LinkedIn login and job search without applying."""
    from playwright.async_api import async_playwright
    import os

    email = os.getenv("LINKEDIN_EMAIL")
    password = os.getenv("LINKEDIN_PASSWORD")

    if not email or not password:
        logger.warning("LinkedIn credentials not set — skipping LinkedIn dry run")
        return

    logger.info("🔵 [DRY RUN] Testing LinkedIn...")
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(viewport={"width": 1280, "height": 800})
        page = await context.new_page()

        try:
            await page.goto("https://www.linkedin.com/login", wait_until="domcontentloaded")
            await page.fill("#username", email)
            await page.fill("#password", password)
            await page.click('[data-litms-control-urn="login-submit"]')
            await page.wait_for_load_state("networkidle", timeout=15000)

            if "feed" in page.url or "checkpoint" in page.url:
                logger.success("✅ LinkedIn login OK")

                # Search for jobs
                keywords = "%20".join(profile["filters"]["job_titles"][0].split())
                await page.goto(f"https://www.linkedin.com/jobs/search/?keywords={keywords}&f_LF=f_AL")
                await asyncio.sleep(3)

                cards = await page.query_selector_all(".jobs-search-results__list-item")
                logger.info(f"🔍 LinkedIn: Found {len(cards)} jobs (would apply to matches > {profile['filters']['min_match_score']}%)")
            else:
                logger.error("❌ LinkedIn login failed")
        except Exception as e:
            logger.error(f"LinkedIn dry run error: {e}")
        finally:
            await browser.close()


async def dry_run_naukri(profile: dict):
    """Test Naukri login and job search without applying."""
    from playwright.async_api import async_playwright
    import os

    email = os.getenv("NAUKRI_EMAIL")
    password = os.getenv("NAUKRI_PASSWORD")

    if not email or not password:
        logger.warning("Naukri credentials not set — skipping Naukri dry run")
        return

    logger.info("🟢 [DRY RUN] Testing Naukri...")
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(viewport={"width": 1366, "height": 768})
        page = await context.new_page()

        try:
            await page.goto("https://www.naukri.com/nlogin/login", wait_until="domcontentloaded")
            await asyncio.sleep(2)
            await page.fill('input[placeholder="Enter your active Email ID / Username"]', email)
            await page.fill('input[placeholder="Enter your password"]', password)
            await page.click('button[type="submit"]')
            await page.wait_for_load_state("networkidle", timeout=15000)
            await asyncio.sleep(2)

            if "nlogin" not in page.url:
                logger.success("✅ Naukri login OK")

                title = profile["filters"]["job_titles"][0].lower().replace(" ", "-")
                loc = profile["filters"]["locations"][0].lower()
                await page.goto(f"https://www.naukri.com/{title}-jobs-in-{loc}")
                await asyncio.sleep(3)

                cards = await page.query_selector_all(".jobTuple")
                logger.info(f"🔍 Naukri: Found {len(cards)} jobs")
            else:
                logger.error("❌ Naukri login failed")
        except Exception as e:
            logger.error(f"Naukri dry run error: {e}")
        finally:
            await browser.close()


def test_cover_letters(profile: dict):
    """Generate sample cover letters for a few test jobs."""
    logger.info("✨ [DRY RUN] Testing cover letter generation...")
    test_jobs = [
        {"title": "SDE-2", "company": "Razorpay", "work_mode": "Hybrid",
         "description": "Python, Django, REST APIs required"},
        {"title": "Backend Engineer", "company": "Swiggy", "work_mode": "Remote",
         "description": "Node.js, PostgreSQL, Redis required"},
    ]
    for job in test_jobs:
        letter = generate_cover_letter(job, profile)
        logger.info(f"  📝 {job['title']} @ {job['company']}: {len(letter)} chars")
        print(f"\n  --- Cover letter for {job['company']} ---")
        print(f"  {letter[:200]}...")
        print()


def test_match_scoring(profile: dict):
    """Test match scoring on sample jobs."""
    logger.info("🎯 [DRY RUN] Testing match scoring...")
    test_jobs = [
        {"title": "Python Backend Engineer", "company": "Razorpay", "location": "Hyderabad",
         "description": "Python, Django, PostgreSQL, AWS, Docker, REST APIs"},
        {"title": "React Developer", "company": "Meesho", "location": "Remote",
         "description": "React, JavaScript, Node.js, Redux, REST APIs"},
        {"title": "Java Developer", "company": "Infosys", "location": "Pune",
         "description": "Java, Spring Boot, Hibernate, Oracle DB"},
    ]
    for job in test_jobs:
        score = compute_match_score(job, profile)
        status = "✅ APPLY" if score >= profile["filters"]["min_match_score"] else "⏭ SKIP"
        logger.info(f"  {status}  {score:3d}%  {job['title']} @ {job['company']}")


async def main():
    print("\n🧪 ApplyBot Dry Run — Testing without submitting applications\n")
    profile = load_profile()

    # Local tests (no browser)
    test_match_scoring(profile)
    test_cover_letters(profile)

    # Browser tests
    choice = input("\n▶ Run browser tests (LinkedIn + Naukri login)? [y/N]: ").strip().lower()
    if choice == 'y':
        await dry_run_linkedin(profile)
        await dry_run_naukri(profile)

    print("\n✅ Dry run complete. If all checks passed, run: python main.py\n")


if __name__ == "__main__":
    asyncio.run(main())

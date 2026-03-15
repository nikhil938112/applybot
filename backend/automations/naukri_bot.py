"""
automations/naukri_bot.py — Naukri Quick Apply automation using Playwright
"""
import os
import asyncio
from playwright.async_api import async_playwright, Page
from loguru import logger
from utils.helpers import human_delay, type_like_human, already_applied, save_application, compute_match_score
from utils.cover_letter import generate_cover_letter


NAUKRI_URL = "https://www.naukri.com"


class NaukriBot:
    def __init__(self, profile: dict):
        self.profile = profile
        self.email = os.getenv("NAUKRI_EMAIL")
        self.password = os.getenv("NAUKRI_PASSWORD")
        self.applied_count = 0
        self.page: Page = None

    async def start(self, headless: bool = False):
        playwright = await async_playwright().start()
        browser = await playwright.chromium.launch(
            headless=headless,
            args=["--disable-blink-features=AutomationControlled"]
        )
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/125.0 Safari/537.36",
            viewport={"width": 1366, "height": 768}
        )
        self.page = await context.new_page()
        self.browser = browser
        logger.info("🟢 Naukri bot started")

    async def login(self) -> bool:
        try:
            await self.page.goto(f"{NAUKRI_URL}/nlogin/login", wait_until="domcontentloaded")
            await human_delay(2, 3)

            await type_like_human(self.page, 'input[placeholder="Enter your active Email ID / Username"]', self.email)
            await type_like_human(self.page, 'input[placeholder="Enter your password"]', self.password)
            await human_delay(0.5, 1)
            await self.page.click('button[type="submit"]')
            await self.page.wait_for_load_state("networkidle", timeout=15000)

            if "mnjuser" in self.page.url or "myapplications" in self.page.url:
                logger.success("✅ Naukri login successful")
                return True

            # Check for logged-in state via profile icon
            profile_icon = await self.page.query_selector('.nI-gNb-menuItem--profile')
            if profile_icon:
                logger.success("✅ Naukri login successful")
                return True

            logger.error("❌ Naukri login failed — check credentials")
            return False
        except Exception as e:
            logger.error(f"Naukri login error: {e}")
            return False

    async def search_jobs(self) -> list:
        """Search Naukri for matching jobs."""
        jobs = []
        filters = self.profile["filters"]
        keyword = "%20".join(filters["job_titles"][0].split())
        location = "%2C%20".join(filters["locations"][:2])

        search_url = (
            f"{NAUKRI_URL}/{filters['job_titles'][0].lower().replace(' ', '-')}"
            f"-jobs-in-{filters['locations'][0].lower()}?src=jobsearchDesk&stype=1"
        )

        try:
            await self.page.goto(search_url, wait_until="domcontentloaded")
            await human_delay(2, 3)

            job_cards = await self.page.query_selector_all('.jobTuple')
            if not job_cards:
                job_cards = await self.page.query_selector_all('[class*="jobTupleHeader"]')

            logger.info(f"🔍 Naukri: Found {len(job_cards)} job listings")

            for card in job_cards[:20]:
                try:
                    title_el = await card.query_selector('.title')
                    company_el = await card.query_selector('.subTitle')
                    location_el = await card.query_selector('.location')
                    link_el = await card.query_selector('a.title')

                    if not title_el:
                        continue

                    job = {
                        "platform": "naukri",
                        "title": (await title_el.inner_text()).strip(),
                        "company": (await company_el.inner_text()).strip() if company_el else "Unknown",
                        "location": (await location_el.inner_text()).strip() if location_el else "",
                        "url": await link_el.get_attribute("href") if link_el else "",
                        "description": "",
                        "work_mode": "Hybrid"
                    }
                    job["match_score"] = compute_match_score(job, self.profile)
                    jobs.append(job)
                except Exception:
                    continue

        except Exception as e:
            logger.error(f"Naukri search error: {e}")

        return jobs

    async def apply_to_job(self, job: dict) -> bool:
        """Apply to a single Naukri job."""
        company = job["company"].strip()
        title = job["title"].strip()

        if already_applied(company, title, self.profile["filters"]["skip_reapply_days"]):
            logger.info(f"⏭ Skipping (already applied): {title} @ {company}")
            save_application({**job, "status": "skipped", "reason": "already_applied"})
            return False

        if job["match_score"] < self.profile["filters"]["min_match_score"]:
            logger.info(f"⏭ Skipping (low match {job['match_score']}%): {title} @ {company}")
            save_application({**job, "status": "skipped", "reason": "low_match"})
            return False

        try:
            await self.page.goto(job["url"], wait_until="domcontentloaded")
            await human_delay(2, 3)

            # Try Quick Apply button
            apply_btn = await self.page.query_selector('.apply-button')
            if not apply_btn:
                apply_btn = await self.page.query_selector('[class*="apply"]')

            if not apply_btn:
                logger.info(f"⏭ No apply button found: {title}")
                return False

            await apply_btn.click()
            await human_delay(2, 3)

            # Handle apply modal/popup
            success = await self._handle_apply_modal(job)

            if success:
                save_application({**job, "status": "applied"})
                self.applied_count += 1
                logger.success(f"✅ Applied: {title} @ {company} (Match: {job['match_score']}%)")
                return True
            else:
                save_application({**job, "status": "failed", "reason": "apply_modal_error"})
                return False

        except Exception as e:
            logger.error(f"Naukri apply error for {title}: {e}")
            save_application({**job, "status": "failed", "reason": str(e)})
            return False

    async def _handle_apply_modal(self, job: dict) -> bool:
        """Handle the Naukri application popup or redirect."""
        await human_delay(1.5, 2.5)

        # Check for simple confirm/submit button (Quick Apply)
        for selector in ['button[class*="submit"]', 'button[class*="apply"]', '.btn-primary']:
            btn = await self.page.query_selector(selector)
            if btn:
                btn_text = await btn.inner_text()
                if any(w in btn_text.lower() for w in ["apply", "submit", "confirm"]):
                    await btn.click()
                    await human_delay(1.5, 2)
                    return True

        # Handle cover letter field if present
        cl_field = await self.page.query_selector('textarea[placeholder*="cover"]')
        if cl_field:
            cover = generate_cover_letter(job, self.profile)
            await cl_field.fill(cover)
            await human_delay(0.5, 1)

        # Try final submit
        submit = await self.page.query_selector('button[type="submit"]')
        if submit:
            await submit.click()
            await human_delay(1.5, 2)
            return True

        return False

    async def run(self, max_apps: int = 25) -> int:
        if not self.email or not self.password:
            logger.error("Naukri credentials missing in .env")
            return 0

        await self.start(headless=os.getenv("HEADLESS", "false").lower() == "true")

        if not await self.login():
            await self.browser.close()
            return 0

        jobs = await self.search_jobs()
        logger.info(f"🎯 Naukri: {len(jobs)} jobs found, processing...")

        for job in jobs:
            if self.applied_count >= max_apps:
                break
            await self.apply_to_job(job)
            await human_delay(3, 7)

        await self.browser.close()
        logger.success(f"🟢 Naukri session complete: {self.applied_count} applications")
        return self.applied_count

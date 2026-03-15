"""
automations/indeed_bot.py — Indeed Apply automation using Playwright
"""
import os
from playwright.async_api import async_playwright, Page
from loguru import logger
from utils.helpers import human_delay, type_like_human, already_applied, save_application, compute_match_score
from utils.cover_letter import generate_cover_letter


INDEED_URL = "https://in.indeed.com"


class IndeedBot:
    def __init__(self, profile: dict):
        self.profile = profile
        self.email = os.getenv("INDEED_EMAIL")
        self.password = os.getenv("INDEED_PASSWORD")
        self.applied_count = 0
        self.page: Page = None
        self.browser = None

    async def start(self, headless: bool = False):
        playwright = await async_playwright().start()
        self.browser = await playwright.chromium.launch(
            headless=headless,
            args=["--disable-blink-features=AutomationControlled"]
        )
        context = await self.browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/125.0 Safari/537.36",
            viewport={"width": 1280, "height": 800}
        )
        self.page = await context.new_page()
        logger.info("🟡 Indeed bot started")

    async def login(self) -> bool:
        try:
            await self.page.goto(f"{INDEED_URL}/account/login", wait_until="domcontentloaded")
            await human_delay(2, 3)

            email_field = await self.page.query_selector('input[type="email"]')
            if not email_field:
                logger.warning("Indeed login page structure unexpected")
                return False

            await type_like_human(self.page, 'input[type="email"]', self.email)
            await self.page.click('[type="submit"]')
            await human_delay(1.5, 2.5)

            password_field = await self.page.query_selector('input[type="password"]')
            if password_field:
                await type_like_human(self.page, 'input[type="password"]', self.password)
                await self.page.click('[type="submit"]')
                await self.page.wait_for_load_state("networkidle", timeout=15000)

            if "indeed.com" in self.page.url and "login" not in self.page.url:
                logger.success("✅ Indeed login successful")
                return True

            logger.error("❌ Indeed login failed")
            return False
        except Exception as e:
            logger.error(f"Indeed login error: {e}")
            return False

    async def search_jobs(self) -> list:
        """Search Indeed India for jobs."""
        jobs = []
        filters = self.profile["filters"]
        query = "+".join(filters["job_titles"][0].split())
        location = filters["locations"][0].replace(" ", "+")

        search_url = f"{INDEED_URL}/jobs?q={query}&l={location}&sort=date&fromage=7"

        try:
            await self.page.goto(search_url, wait_until="domcontentloaded")
            await human_delay(2, 3)

            job_cards = await self.page.query_selector_all('.job_seen_beacon')
            if not job_cards:
                job_cards = await self.page.query_selector_all('[class*="jobsearch-ResultsList"] li')

            logger.info(f"🔍 Indeed: Found {len(job_cards)} job listings")

            for card in job_cards[:20]:
                try:
                    title_el = await card.query_selector('[class*="jobTitle"]')
                    company_el = await card.query_selector('[data-testid="company-name"]')
                    location_el = await card.query_selector('[data-testid="text-location"]')
                    link_el = await card.query_selector('a[id^="job_"]')

                    if not title_el:
                        continue

                    href = await link_el.get_attribute("href") if link_el else ""
                    full_url = f"{INDEED_URL}{href}" if href.startswith("/") else href

                    job = {
                        "platform": "indeed",
                        "title": (await title_el.inner_text()).strip(),
                        "company": (await company_el.inner_text()).strip() if company_el else "Unknown",
                        "location": (await location_el.inner_text()).strip() if location_el else "",
                        "url": full_url,
                        "description": "",
                        "work_mode": "On-site"
                    }
                    job["match_score"] = compute_match_score(job, self.profile)
                    jobs.append(job)
                except Exception:
                    continue

        except Exception as e:
            logger.error(f"Indeed search error: {e}")

        return jobs

    async def apply_to_job(self, job: dict) -> bool:
        """Apply to a single Indeed job."""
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

            # Find Apply Now / Easily Apply button
            apply_btn = None
            for selector in ['#indeedApplyButton', '.ia-IndeedApplyButton', '[data-tn-element="applyButton"]', 'a[href*="apply"]']:
                apply_btn = await self.page.query_selector(selector)
                if apply_btn:
                    break

            if not apply_btn:
                logger.info(f"⏭ No apply button: {title} @ {company}")
                return False

            await apply_btn.click()
            await human_delay(2, 3)

            # Handle Indeed's iframed apply flow
            success = await self._handle_apply_flow(job)

            if success:
                save_application({**job, "status": "applied"})
                self.applied_count += 1
                logger.success(f"✅ Applied: {title} @ {company} (Match: {job['match_score']}%)")
                return True

            save_application({**job, "status": "failed", "reason": "apply_flow_error"})
            return False

        except Exception as e:
            logger.error(f"Indeed apply error for {title}: {e}")
            save_application({**job, "status": "failed", "reason": str(e)})
            return False

    async def _handle_apply_flow(self, job: dict) -> bool:
        """Handle Indeed's multi-step apply flow."""
        p = self.profile["personal"]
        max_steps = 6

        for step in range(max_steps):
            await human_delay(1.5, 2.5)

            # Fill common fields
            for field_map in [
                ('input[name*="applicantName"]', p["full_name"]),
                ('input[name*="phone"]', p["phone"]),
                ('input[type="email"]', p["email"]),
            ]:
                el = await self.page.query_selector(field_map[0])
                if el:
                    await el.fill(field_map[1])

            # Cover letter
            cl = await self.page.query_selector('textarea[name*="coverLetter"]')
            if cl:
                await cl.fill(generate_cover_letter(job, self.profile))

            # Check for Continue / Next
            for btn_text in ["Continue", "Next", "Review"]:
                btn = await self.page.query_selector(f'button:has-text("{btn_text}")')
                if btn:
                    await btn.click()
                    break

            # Check for Submit
            submit = await self.page.query_selector('button:has-text("Submit")')
            if submit:
                await submit.click()
                await human_delay(2, 3)
                return True

        return False

    async def run(self, max_apps: int = 25) -> int:
        if not self.email or not self.password:
            logger.error("Indeed credentials missing in .env")
            return 0

        await self.start(headless=os.getenv("HEADLESS", "false").lower() == "true")

        if not await self.login():
            await self.browser.close()
            return 0

        jobs = await self.search_jobs()
        logger.info(f"🎯 Indeed: {len(jobs)} jobs found, processing...")

        for job in jobs:
            if self.applied_count >= max_apps:
                break
            await self.apply_to_job(job)
            await human_delay(3, 7)

        await self.browser.close()
        logger.success(f"🟡 Indeed session complete: {self.applied_count} applications")
        return self.applied_count

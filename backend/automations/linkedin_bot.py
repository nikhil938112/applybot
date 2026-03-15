"""
automations/linkedin_bot.py — LinkedIn Easy Apply automation using Playwright
"""
import os
import asyncio
from playwright.async_api import async_playwright, Page, Browser
from loguru import logger
from utils.helpers import human_delay, type_like_human, already_applied, save_application, compute_match_score
from utils.cover_letter import generate_cover_letter


LINKEDIN_URL = "https://www.linkedin.com"


class LinkedInBot:
    def __init__(self, profile: dict):
        self.profile = profile
        self.email = os.getenv("LINKEDIN_EMAIL")
        self.password = os.getenv("LINKEDIN_PASSWORD")
        self.applied_count = 0
        self.page: Page = None
        self.browser: Browser = None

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
        logger.info("🔵 LinkedIn bot started")

    async def login(self) -> bool:
        try:
            await self.page.goto(f"{LINKEDIN_URL}/login", wait_until="domcontentloaded")
            await human_delay(1.5, 2.5)
            await type_like_human(self.page, "#username", self.email)
            await type_like_human(self.page, "#password", self.password)
            await self.page.click('[data-litms-control-urn="login-submit"]')
            await self.page.wait_for_load_state("networkidle", timeout=15000)
            if "feed" in self.page.url or "checkpoint" in self.page.url:
                logger.success("✅ LinkedIn login successful")
                return True
            logger.error("❌ LinkedIn login failed")
            return False
        except Exception as e:
            logger.error(f"LinkedIn login error: {e}")
            return False

    async def search_jobs(self) -> list:
        """Search for jobs matching profile filters."""
        jobs = []
        filters = self.profile["filters"]
        keywords = " OR ".join(filters["job_titles"][:3])
        locations = filters["locations"][0]  # Primary location

        search_url = (
            f"{LINKEDIN_URL}/jobs/search/?"
            f"keywords={keywords.replace(' ', '%20')}"
            f"&location={locations.replace(' ', '%20')}"
            f"&f_LF=f_AL"  # Easy Apply filter
            f"&sortBy=DD"   # Sort by date
        )

        try:
            await self.page.goto(search_url, wait_until="domcontentloaded")
            await human_delay(2, 3)
            await self.page.wait_for_selector(".jobs-search-results__list", timeout=10000)

            job_cards = await self.page.query_selector_all(".jobs-search-results__list-item")
            logger.info(f"🔍 LinkedIn: Found {len(job_cards)} job listings")

            for card in job_cards[:20]:
                try:
                    title_el = await card.query_selector(".job-card-list__title")
                    company_el = await card.query_selector(".job-card-container__primary-description")
                    location_el = await card.query_selector(".job-card-container__metadata-item")
                    link_el = await card.query_selector("a.job-card-list__title")

                    if not title_el:
                        continue

                    job = {
                        "platform": "linkedin",
                        "title": await title_el.inner_text(),
                        "company": await company_el.inner_text() if company_el else "Unknown",
                        "location": await location_el.inner_text() if location_el else "",
                        "url": await link_el.get_attribute("href") if link_el else "",
                        "description": "",
                        "work_mode": "Hybrid"
                    }
                    job["match_score"] = compute_match_score(job, self.profile)
                    jobs.append(job)
                except Exception:
                    continue
        except Exception as e:
            logger.error(f"LinkedIn job search error: {e}")

        return jobs

    async def apply_to_job(self, job: dict) -> bool:
        """Apply to a single job using Easy Apply."""
        company = job["company"].strip()
        title = job["title"].strip()

        # Duplicate check
        if already_applied(company, title, self.profile["filters"]["skip_reapply_days"]):
            logger.info(f"⏭ Skipping (already applied): {title} @ {company}")
            save_application({**job, "status": "skipped", "reason": "already_applied"})
            return False

        # Match score check
        if job["match_score"] < self.profile["filters"]["min_match_score"]:
            logger.info(f"⏭ Skipping (low match {job['match_score']}%): {title} @ {company}")
            save_application({**job, "status": "skipped", "reason": "low_match"})
            return False

        try:
            job_url = f"{LINKEDIN_URL}{job['url']}" if job["url"].startswith("/") else job["url"]
            await self.page.goto(job_url, wait_until="domcontentloaded")
            await human_delay(2, 3)

            # Click Easy Apply button
            easy_apply_btn = await self.page.query_selector(".jobs-apply-button--top-card")
            if not easy_apply_btn:
                logger.info(f"⏭ No Easy Apply: {title} @ {company}")
                return False

            await easy_apply_btn.click()
            await human_delay(1.5, 2.5)

            # Handle multi-step Easy Apply modal
            success = await self._handle_easy_apply_modal(job)

            if success:
                save_application({**job, "status": "applied"})
                self.applied_count += 1
                logger.success(f"✅ Applied: {title} @ {company} (Match: {job['match_score']}%)")
                return True
            else:
                save_application({**job, "status": "failed", "reason": "modal_error"})
                return False

        except Exception as e:
            logger.error(f"Apply error for {title} @ {company}: {e}")
            save_application({**job, "status": "failed", "reason": str(e)})
            return False

    async def _handle_easy_apply_modal(self, job: dict) -> bool:
        """Step through Easy Apply modal pages."""
        p = self.profile["personal"]
        exp = self.profile["experience"]
        max_steps = 8

        for step in range(max_steps):
            await human_delay(1, 2)

            # Fill phone if field exists
            phone_field = await self.page.query_selector('input[id*="phoneNumber"]')
            if phone_field:
                await phone_field.fill(p["phone"])

            # Fill cover letter if textarea exists
            cover_textarea = await self.page.query_selector('textarea[id*="cover-letter"]')
            if cover_textarea:
                cover = generate_cover_letter(job, self.profile)
                await cover_textarea.fill(cover)

            # Handle yes/no radio buttons (experience questions)
            radios = await self.page.query_selector_all('input[type="radio"]')
            for radio in radios:
                label = await radio.get_attribute("aria-label") or ""
                if "yes" in label.lower():
                    await radio.click()
                    break

            # Fill numeric experience fields
            number_inputs = await self.page.query_selector_all('input[type="text"][id*="year"]')
            for inp in number_inputs:
                await inp.fill(str(exp["years"]))

            # Check for Submit button
            submit_btn = await self.page.query_selector('button[aria-label="Submit application"]')
            if submit_btn:
                await submit_btn.click()
                await human_delay(1.5, 2)
                return True

            # Try Next button
            next_btn = await self.page.query_selector('button[aria-label="Continue to next step"]')
            if next_btn:
                await next_btn.click()
                continue

            # Try Review button
            review_btn = await self.page.query_selector('button[aria-label="Review your application"]')
            if review_btn:
                await review_btn.click()
                continue

            # If no nav buttons found, we're stuck
            logger.warning(f"Easy Apply modal stuck at step {step}")
            break

        return False

    async def run(self, max_apps: int = 25) -> int:
        """Main run loop — search and apply."""
        if not self.email or not self.password:
            logger.error("LinkedIn credentials missing in .env")
            return 0

        await self.start(headless=os.getenv("HEADLESS", "false").lower() == "true")

        if not await self.login():
            await self.browser.close()
            return 0

        jobs = await self.search_jobs()
        logger.info(f"🎯 LinkedIn: {len(jobs)} jobs found, applying to matches...")

        for job in jobs:
            if self.applied_count >= max_apps:
                logger.info(f"Daily limit reached ({max_apps})")
                break
            await self.apply_to_job(job)
            await human_delay(3, 6)  # Pause between applications

        await self.browser.close()
        logger.success(f"🔵 LinkedIn session complete: {self.applied_count} applications submitted")
        return self.applied_count

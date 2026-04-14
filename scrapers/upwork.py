import re
from typing import Optional
from .base import JobListing, ScrapeResult


class UpworkScraper:
    """Scrape job listings from Upwork.com."""

    BASE_URL = "https://www.upwork.com"

    JOB_CATEGORIES = {
        "bot_dev": "/freelance-jobs/subcategory/bot-development/",
        "web_dev": "/freelance-jobs/subcategory/web-development/",
        "data_scraping": "/freelance-jobs/subcategory/data-scraping/",
        "api_dev": "/freelance-jobs/subcategory/api-development/",
        "python": "/freelance-jobs/subcategory/python/",
    }

    async def scrape_category(self, category: str, max_pages: int = 3) -> ScrapeResult:
        """Scrape an Upwork category."""
        listings = []
        errors = []

        if category not in self.JOB_CATEGORIES:
            errors.append(f"Unknown category: {category}")
            return ScrapeResult(source="upwork", listings=[], errors=errors)

        url = f"{self.BASE_URL}{self.JOB_CATEGORIES[category]}"

        try:
            await self.page.goto(url, timeout=30000)
            await self.page.wait_for_load_state("networkidle", timeout=20000)

            for page_num in range(1, max_pages + 1):
                if page_num > 1:
                    page_url = f"{url}?page={page_num}"
                    await self.page.goto(page_url, timeout=30000)
                    await self.page.wait_for_load_state("networkidle", timeout=20000)

                # Upwork job cards
                cards = await self.page.query_selector_all(
                    "section[data-test='JobTile'] article, .job-tile, [data-test='job-tile']"
                )

                for card in cards:
                    try:
                        title_el = await card.query_selector("h3, [data-test='job-title'], a[href*='/jobs/']")
                        title = await title_el.inner_text() if title_el else ""

                        link_el = await card.query_selector("a[href*='/jobs/']")
                        href = await link_el.get_attribute("href") if link_el else ""
                        url_link = f"{self.BASE_URL}{href}" if href.startswith("/") else href

                        budget_el = await card.query_selector("[data-test='budget'], .budget, .rate")
                        budget_text = await budget_el.inner_text() if budget_el else ""
                        budget_amount = self._extract_amount(budget_text)

                        desc_el = await card.query_selector("[data-test='job-description'], .description")
                        description = await desc_el.inner_text() if desc_el else ""

                        skills_els = await card.query_selector_all("[data-test='skill'], .skill-tag, .skills li")
                        skills = []
                        for s in skills_els:
                            t = await s.inner_text()
                            if t:
                                skills.append(t.strip())

                        posted_el = await card.query_selector("time, [data-test='posted-on']")
                        posted = await posted_el.get_attribute("datetime") if posted_el else None

                        listing = JobListing(
                            source="upwork",
                            title=title.strip(),
                            url=url_link,
                            budget=budget_text.strip() if budget_text else None,
                            budget_amount=budget_amount,
                            description=description.strip()[:500] if description else None,
                            skills=skills[:10],
                            posted_at=posted,
                            job_type="hourly" if "hr" in budget_text.lower() else "fixed",
                        )
                        listings.append(listing)
                    except Exception as e:
                        errors.append(f"Card parse: {str(e)}")

        except Exception as e:
            errors.append(f"Navigation: {str(e)}")

        return ScrapeResult(source="upwork", listings=listings, errors=errors)

    def _extract_amount(self, text: str) -> Optional[int]:
        if not text:
            return None
        # Upwork: "$500", "$50/hr", "¥50000"
        patterns = [r'\$[\d,]+', r'¥[\d,]+', r'([\d,]+)\s*円']
        for pattern in patterns:
            m = re.search(pattern, text)
            if m:
                num_str = re.sub(r'[^\d]', '', m.group())
                return int(num_str)
        return None

    async def close(self):
        if self.page:
            await self.page.close()

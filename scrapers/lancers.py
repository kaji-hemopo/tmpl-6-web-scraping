import re
from typing import Optional
from datetime import datetime
from .base import JobListing, ScrapeResult


class LancersScraper:
    """Scrape job listings from Lancers.jp."""

    BASE_URL = "https://www.lancers.jp"
    CATEGORIES = {
        "line_bot": "/menu/browse/programming_tech/chatbots/line",
        "web_dev": "/menu/browse/programming_tech/web_application",
        "api_dev": "/menu/browse/programming_tech/api",
        "ocr_data": "/menu/browse/business/accounting",
        "scraping": "/menu/browse/business/data_entry",
    }

    def __init__(self, playwright_page=None, http_client=None):
        self.page = playwright_page
        self.client = http_client

    async def scrape_category(self, category: str, max_pages: int = 3) -> ScrapeResult:
        """Scrape a Lancers category for job listings."""
        listings = []
        errors = []

        if category not in self.CATEGORIES:
            errors.append(f"Unknown category: {category}")
            return ScrapeResult(source="lancers", listings=[], errors=errors)

        url = f"{self.BASE_URL}{self.CATEGORIES[category]}"
        
        try:
            await self.page.goto(url, timeout=30000)
            await self.page.wait_for_load_state("networkidle", timeout=15000)

            for page_num in range(1, max_pages + 1):
                if page_num > 1:
                    page_url = f"{url}?page={page_num}"
                    await self.page.goto(page_url, timeout=30000)
                    await self.page.wait_for_load_state("networkidle", timeout=15000)

                # Extract job cards
                cards = await self.page.query_selector_all("div.c-job__item, div[itemtype='http://schema.org/JobPosting']")
                
                for card in cards:
                    try:
                        title_el = await card.query_selector("h3, .c-job__title, a[href*='/work/']")
                        title = await title_el.inner_text() if title_el else ""
                        
                        link_el = await card.query_selector("a[href*='/work/']")
                        href = await link_el.get_attribute("href") if link_el else ""
                        url_link = f"{self.BASE_URL}{href}" if href.startswith("/") else href

                        budget_el = await card.query_selector(".c-job__budget, .budget, [class*='budget']")
                        budget_text = await budget_el.inner_text() if budget_el else ""
                        budget_amount = self._extract_amount(budget_text)

                        desc_el = await card.query_selector(".c-job__desc, .description, [class*='desc']")
                        description = await desc_el.inner_text() if desc_el else ""

                        date_el = await card.query_selector("time, [class*='date'], [class*='posted']")
                        posted = await date_el.get_attribute("datetime") if date_el else None
                        if not posted:
                            posted = await date_el.inner_text() if date_el else None

                        loc_el = await card.query_selector("[class*='location'], [class*='area']")
                        location = await loc_el.inner_text() if loc_el else "Remote"

                        listing = JobListing(
                            source="lancers",
                            title=title.strip(),
                            url=url_link,
                            budget=budget_text.strip() if budget_text else None,
                            budget_amount=budget_amount,
                            description=description.strip()[:500] if description else None,
                            posted_at=posted,
                            location=location.strip() if location else "Remote",
                            job_type="fixed",
                        )
                        listings.append(listing)
                    except Exception as e:
                        errors.append(f"Card parse error: {str(e)}")

        except Exception as e:
            errors.append(f"Navigation error: {str(e)}")

        return ScrapeResult(source="lancers", listings=listings, errors=errors)

    def _extract_amount(self, text: str) -> Optional[int]:
        """Extract JPY amount from budget string."""
        if not text:
            return None
        # Match patterns like "¥50,000", "5万円", "50000円"
        patterns = [
            r'¥[\d,]+',
            r'([\d,]+)\s*円',
            r'([\d,]+)\s*万円',
        ]
        for pattern in patterns:
            m = re.search(pattern, text)
            if m:
                num_str = re.sub(r'[^\d]', '', m.group())
                if '万' in text and len(num_str) <= 2:
                    # 5万円 → 50000
                    return int(num_str) * 10000
                return int(num_str)
        return None

    async def close(self):
        if self.page:
            await self.page.close()

import re
from typing import Optional
from .base import JobListing, ScrapeResult


class CoconalaScraper:
    """Scrape service listings from coconala.com."""

    BASE_URL = "https://coconala.com"

    CATEGORIES = {
        "web_dev": "/categories/11",
        "scraping": "/categories/14",  # data processing
        "bot": "/categories/15",  # bots/automation
        "api": "/categories/134",
    }

    async def scrape_category(self, category: str, max_pages: int = 3) -> ScrapeResult:
        listings = []
        errors = []

        if category not in self.CATEGORIES:
            errors.append(f"Unknown category: {category}")
            return ScrapeResult(source="coconala", listings=[], errors=errors)

        url = f"{self.BASE_URL}{self.CATEGORIES[category]}"

        try:
            await self.page.goto(url, timeout=30000)
            await self.page.wait_for_load_state("networkidle", timeout=15000)

            for page_num in range(1, max_pages + 1):
                if page_num > 1:
                    page_url = f"{url}?page={page_num}"
                    await self.page.goto(page_url, timeout=30000)
                    await self.page.wait_for_load_state("networkidle", timeout=15000)

                cards = await self.page.query_selector_all(
                    "article.service-card, .c-illust__item, [data-test='service-card']"
                )

                for card in cards:
                    try:
                        title_el = await card.query_selector("h3, .title, a[href*='/services/']")
                        title = await title_el.inner_text() if title_el else ""

                        link_el = await card.query_selector("a[href*='/services/']")
                        href = await link_el.get_attribute("href") if link_el else ""
                        url_link = f"{self.BASE_URL}{href}" if href.startswith("/") else href

                        price_el = await card.query_selector(".price, [class*='price'], .c-price")
                        price_text = await price_el.inner_text() if price_el else ""
                        price_amount = self._extract_amount(price_text)

                        desc_el = await card.query_selector(".desc, .description, [class*='desc']")
                        description = await desc_el.inner_text() if desc_el else ""

                        seller_el = await card.query_selector("[class*='seller'], .provider")
                        seller = await seller_el.inner_text() if seller_el else None

                        listing = JobListing(
                            source="coconala",
                            title=title.strip(),
                            url=url_link,
                            budget=price_text.strip() if price_text else None,
                            budget_amount=price_amount,
                            description=description.strip()[:500] if description else None,
                            company=seller.strip() if seller else None,
                            job_type="fixed",
                        )
                        listings.append(listing)
                    except Exception as e:
                        errors.append(f"Card parse: {str(e)}")

        except Exception as e:
            errors.append(f"Navigation: {str(e)}")

        return ScrapeResult(source="coconala", listings=listings, errors=errors)

    def _extract_amount(self, text: str) -> Optional[int]:
        if not text:
            return None
        patterns = [r'¥[\d,]+', r'([\d,]+)\s*円', r'([\d,]+)\s*万円']
        for pattern in patterns:
            m = re.search(pattern, text)
            if m:
                num_str = re.sub(r'[^\d]', '', m.group())
                if '万' in text and len(num_str) <= 2:
                    return int(num_str) * 10000
                return int(num_str)
        return None

    async def close(self):
        if self.page:
            await self.page.close()

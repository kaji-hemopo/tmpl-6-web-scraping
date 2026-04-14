"""
Scraper orchestration service — coordinates Playwright + scraper classes.
"""

from typing import Optional
from scrapers import LancersScraper, UpworkScraper, CoconalaScraper
from scrapers.base import ScrapeResult


class ScraperOrchestrator:
    """High-level orchestrator for all scrapers."""

    SCRAPER_MAP = {
        "lancers": LancersScraper,
        "upwork": UpworkScraper,
        "coconala": CoconalaScraper,
    }

    def __init__(self, playwright_page):
        self.page = playwright_page

    async def scrape_lancers(self, category: str, max_pages: int = 3) -> ScrapeResult:
        scraper = LancersScraper(playwright_page=self.page)
        return await scraper.scrape_category(category, max_pages)

    async def scrape_upwork(self, category: str, max_pages: int = 3) -> ScrapeResult:
        scraper = UpworkScraper(playwright_page=self.page)
        return await scraper.scrape_category(category, max_pages)

    async def scrape_coconala(self, category: str, max_pages: int = 3) -> ScrapeResult:
        scraper = CoconalaScraper(playwright_page=self.page)
        return await scraper.scrape_category(category, max_pages)

    async def scrape_all(self, max_pages: int = 2) -> dict[str, ScrapeResult]:
        """Scrape all known categories across all sources."""
        results = {}
        
        # Lancers
        for cat in ["line_bot", "web_dev", "api_dev", "scraping"]:
            scraper = LancersScraper(playwright_page=self.page)
            results[f"lancers_{cat}"] = await scraper.scrape_category(cat, max_pages)

        # Upwork
        for cat in ["bot_dev", "web_dev", "data_scraping"]:
            scraper = UpworkScraper(playwright_page=self.page)
            results[f"upwork_{cat}"] = await scraper.scrape_category(cat, max_pages)

        # Coconala
        for cat in ["web_dev", "bot", "scraping"]:
            scraper = CoconalaScraper(playwright_page=self.page)
            results[f"coconala_{cat}"] = await scraper.scrape_category(cat, max_pages)

        return results

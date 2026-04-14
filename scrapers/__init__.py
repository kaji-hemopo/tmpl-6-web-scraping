"""
TMPL-6: Web Scraping Pipeline
Generic scraping framework for Lancers, Upwork, クラウドワークス, coconala.
Supports: Playwright + BeautifulSoup, Docker, cron scheduling, CSV/JSON export.
"""

# Scrapers
from .lancers import LancersScraper
from .upwork import UpworkScraper
from .coconala import CoconalaScraper
from .base import JobListing, ScrapeResult

__all__ = ["LancersScraper", "UpworkScraper", "CoconalaScraper", "JobListing", "ScrapeResult"]

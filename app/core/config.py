from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    APP_NAME: str = "WebScraper API"
    DEBUG: bool = False

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://scraper:scraper@postgres:5432/scraperdb"

    # Redis / Celery
    REDIS_URL: str = "redis://redis:6379/0"
    CELERY_BROKER_URL: str = "redis://redis:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://redis:6379/0"

    # Scrape settings
    DEFAULT_HEADERS: dict = {
        "User-Agent": "Mozilla/5.0 (compatible; WebScraperBot/1.0; +https://example.com/bot)"
    }
    DEFAULT_TIMEOUT: int = 30
    MAX_DEPTH: int = 3
    CONCURRENT_REQUESTS: int = 3

    # Export
    EXPORT_DIR: str = "/data/exports"
    EXPORT_FORMATS: list = ["csv", "json", "xlsx"]

    # Rate limiting
    RATE_LIMIT_REQUESTS: int = 10
    RATE_LIMIT_PERIOD: int = 60  # seconds

    # Playwright (JS-rendered pages)
    PLAYWRIGHT_ENABLED: bool = True
    PLAYWRIGHT_TIMEOUT: int = 30000

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

# Ensure export dir exists
os.makedirs(settings.EXPORT_DIR, exist_ok=True)

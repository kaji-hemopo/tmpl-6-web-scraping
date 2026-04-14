from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, Literal
from datetime import datetime
from enum import Enum


class JobStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    DONE = "done"
    FAILED = "failed"


class ExportFormat(str, Enum):
    CSV = "csv"
    JSON = "json"
    XLSX = "xlsx"


class ScrapeMethod(str, Enum):
    REQUESTS = "requests"      # Fast, static pages
    PLAYWRIGHT = "playwright"  # JS-rendered pages


class CrawlConfig(BaseModel):
    start_urls: list[str] = Field(..., min_length=1)
    crawl_method: ScrapeMethod = ScrapeMethod.REQUESTS
    selectors: dict = {}  # CSS selectors to extract: {"title": "h1", "price": ".price"}
    max_depth: int = 3
    follow_links: bool = False
    allowed_domains: list[str] = []
    rate_limit_per_domain: int = 60  # seconds between requests


class ScrapeJobCreate(BaseModel):
    job_name: str = Field(..., min_length=1, max_length=100)
    crawl_config: CrawlConfig
    export_format: ExportFormat = ExportFormat.CSV
    recurring: bool = False
    recurring_cron: Optional[str] = None  # e.g. "0 */6 * * *" every 6 hours


class ScrapeJob(BaseModel):
    id: str
    job_name: str
    status: JobStatus = JobStatus.PENDING
    crawl_config: CrawlConfig
    export_format: ExportFormat = ExportFormat.CSV
    recurring: bool = False
    recurring_cron: Optional[str] = None
    total_pages: int = 0
    pages_crawled: int = 0
    items_extracted: int = 0
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None


class ScrapeResultItem(BaseModel):
    url: str
    scraped_at: datetime
    data: dict  # Extracted fields


class ScrapeResult(BaseModel):
    job_id: str
    status: JobStatus
    items: list[ScrapeResultItem] = []
    export_file: Optional[str] = None
    error_message: Optional[str] = None


class ScrapeJobResponse(BaseModel):
    job_id: str
    status: JobStatus
    message: str

from dataclasses import dataclass
from typing import Optional
from datetime import datetime


@dataclass
class JobListing:
    source: str
    title: str
    url: str
    budget: Optional[str] = None
    budget_amount: Optional[int] = None  # JPY, extracted
    description: Optional[str] = None
    skills: list[str] = None
    posted_at: Optional[str] = None
    location: Optional[str] = None
    job_type: Optional[str] = None  # remote, hourly, fixed
    company: Optional[str] = None
    raw_html: Optional[str] = None

    def __post_init__(self):
        if self.skills is None:
            self.skills = []

    def to_dict(self) -> dict:
        return {
            "source": self.source,
            "title": self.title,
            "url": self.url,
            "budget": self.budget,
            "budget_amount": self.budget_amount,
            "description": self.description,
            "skills": ",".join(self.skills) if self.skills else "",
            "posted_at": self.posted_at,
            "location": self.location,
            "job_type": self.job_type,
            "company": self.company,
            "scraped_at": datetime.utcnow().isoformat(),
        }


@dataclass
class ScrapeResult:
    source: str
    listings: list[JobListing]
    errors: list[str] = None
    scraped_at: Optional[str] = None
    total_count: int = 0
    new_count: int = 0

    def __post_init__(self):
        if self.errors is None:
            self.errors = []
        if self.scraped_at is None:
            self.scraped_at = datetime.utcnow().isoformat()
        self.total_count = len(self.listings)

    def to_dict(self) -> dict:
        return {
            "source": self.source,
            "scraped_at": self.scraped_at,
            "total_count": self.total_count,
            "new_count": self.new_count,
            "errors": self.errors,
            "listings": [l.to_dict() for l in self.listings],
        }

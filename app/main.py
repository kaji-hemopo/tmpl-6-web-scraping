"""
TMPL-6 Web Scraping Pipeline — FastAPI Application
"""

import asyncio
import json
from datetime import datetime
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from playwright.async_api import async_playwright

from app.services.scraper_service import ScraperOrchestrator
from app.services.storage_service import StorageService
from app.services.scheduler_service import SchedulerService

app = FastAPI(title="TMPL-6 Web Scraping Pipeline", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Services (lazy init)
_storage: Optional[StorageService] = None
_scheduler: Optional[SchedulerService] = None


def get_storage() -> StorageService:
    global _storage
    if _storage is None:
        _storage = StorageService()
    return _storage


def get_scheduler() -> SchedulerService:
    global _scheduler
    if _scheduler is None:
        _scheduler = SchedulerService()
    return _scheduler


# ---- Request/Response Models ----

class ScrapeRequest(BaseModel):
    source: str  # lancers, upwork, coconala
    category: str
    max_pages: int = 3
    export_format: str = "json"  # json or csv


class ScheduleRequest(BaseModel):
    source: str
    category: str
    cron_expr: str  # e.g., "*/20 * * * *"
    enabled: bool = True


class JobListingResponse(BaseModel):
    id: str
    source: str
    title: str
    url: str
    budget: Optional[str]
    budget_amount: Optional[int]
    description: Optional[str]
    skills: str
    posted_at: Optional[str]
    location: Optional[str]
    job_type: Optional[str]
    scraped_at: str


# ---- API Routes ----

@app.get("/health")
async def health():
    return {"status": "ok", "service": "TMPL-6 WebScraper", "ts": datetime.utcnow().isoformat()}


@app.post("/scrape")
async def scrape(request: ScrapeRequest, background: BackgroundTasks):
    """Trigger a scrape job. Returns job_id immediately, runs in background."""
    job_id = f"scrape_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
    
    background.add_task(_run_scrape, job_id, request)
    
    return {"job_id": job_id, "status": "running", "message": f"Scraping {request.source}/{request.category}"}


async def _run_scrape(job_id: str, request: ScrapeRequest):
    """Execute the scrape job."""
    storage = get_storage()
    results = []

    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(
                user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
            )
            page = await context.new_page()

            orchestrator = ScraperOrchestrator(page)
            
            if request.source == "lancers":
                result = await orchestrator.scrape_lancers(request.category, request.max_pages)
            elif request.source == "upwork":
                result = await orchestrator.scrape_upwork(request.category, request.max_pages)
            elif request.source == "coconala":
                result = await orchestrator.scrape_coconala(request.category, request.max_pages)
            else:
                result = None

            await browser.close()

        if result:
            results = result.listings
            # Save to storage
            storage.save_results(f"{job_id}.json", result.to_dict())
            
            # Save CSV if requested
            if request.export_format == "csv":
                storage.save_csv(job_id, results)

    except Exception as e:
        storage.save_error(job_id, str(e))


@app.get("/jobs")
async def list_jobs():
    """List all saved scrape jobs."""
    storage = get_storage()
    return storage.list_jobs()


@app.get("/jobs/{job_id}")
async def get_job(job_id: str):
    """Get results of a specific scrape job."""
    storage = get_storage()
    data = storage.load_job(job_id)
    if not data:
        raise HTTPException(status_code=404, detail="Job not found")
    return data


@app.get("/jobs/{job_id}/download")
async def download_job(job_id: str, format: str = "json"):
    """Download job results as JSON or CSV."""
    storage = get_storage()
    if format == "csv":
        path = storage.get_csv_path(job_id)
    else:
        path = storage.get_json_path(job_id)
    
    if not path or not path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    return {"download_url": str(path), "format": format}


@app.post("/schedule")
async def create_schedule(request: ScheduleRequest):
    """Register a recurring scrape schedule."""
    scheduler = get_scheduler()
    job = scheduler.add_job(
        source=request.source,
        category=request.category,
        cron_expr=request.cron_expr,
        enabled=request.enabled,
    )
    return {"schedule_id": job.id, "status": "created"}


@app.get("/schedules")
async def list_schedules():
    """List all scheduled scrape jobs."""
    scheduler = get_scheduler()
    return scheduler.list_jobs()


@app.delete("/schedule/{schedule_id}")
async def delete_schedule(schedule_id: str):
    """Delete a scheduled job."""
    scheduler = get_scheduler()
    scheduler.remove_job(schedule_id)
    return {"status": "deleted", "schedule_id": schedule_id}


@app.get("/latest")
async def get_latest_listings(source: Optional[str] = None, limit: int = 50):
    """Get most recent listings from all or specific source."""
    storage = get_storage()
    return storage.get_latest_listings(source=source, limit=limit)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

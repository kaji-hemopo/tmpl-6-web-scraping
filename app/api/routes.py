from fastapi import APIRouter, HTTPException, BackgroundTasks
from datetime import datetime
import asyncio

from app.models.schemas import (
    ScrapeJobCreate,
    ScrapeJobResponse,
    ScrapeJob,
    ScrapeResult,
    JobStatus,
)
from app.services.scraper_service import ScraperService
from app.services.exporter_service import ExporterService
from app.services.job_store import job_store

router = APIRouter(prefix="/scrape", tags=["scraping"])


@router.post("/jobs", response_model=ScrapeJobResponse)
async def create_scrape_job(job: ScrapeJobCreate):
    """Submit a new scraping job."""
    created = job_store.create_job(
        job_name=job.job_name,
        crawl_config=job.crawl_config,
        export_format=job.export_format,
        recurring=job.recurring,
        recurring_cron=job.recurring_cron,
        status=JobStatus.PENDING,
    )
    return ScrapeJobResponse(
        job_id=created.id,
        status=created.status,
        message=f"Job '{created.job_name}' created. Submit GET /scrape/jobs/{created.id}/run to start.",
    )


@router.get("/jobs")
async def list_jobs():
    """List all jobs."""
    jobs = job_store.list_jobs()
    return {"count": len(jobs), "jobs": [j.model_dump() for j in jobs]}


@router.get("/jobs/{job_id}")
async def get_job(job_id: str):
    """Get job status and config."""
    job = job_store.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job.model_dump()


@router.post("/jobs/{job_id}/run")
async def run_job(job_id: str, background_tasks: BackgroundTasks):
    """Execute a scraping job."""
    job = job_store.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    if job.status == JobStatus.RUNNING:
        raise HTTPException(status_code=409, detail="Job already running")

    job_store.update_job(job_id, status=JobStatus.RUNNING, started_at=datetime.utcnow())

    async def _run():
        scraper = ScraperService(job_id)
        try:
            config = job.crawl_config
            results = await scraper.scrape(
                start_urls=config.start_urls,
                selectors=config.selectors,
                crawl_method=config.crawl_method,
                max_depth=config.max_depth,
                follow_links=config.follow_links,
                allowed_domains=config.allowed_domains,
                rate_limit_per_domain=config.rate_limit_per_domain,
            )

            export_file = ExporterService.export(results, job.export_format, job.job_name)

            job_store.update_job(
                job_id,
                status=JobStatus.DONE,
                completed_at=datetime.utcnow(),
                pages_crawled=len(results),
                items_extracted=len(results),
            )
        except Exception as e:
            job_store.update_job(
                job_id,
                status=JobStatus.FAILED,
                completed_at=datetime.utcnow(),
                error_message=str(e),
            )
        finally:
            await scraper.close()

    background_tasks.add_task(_run)
    return ScrapeJobResponse(
        job_id=job_id,
        status=JobStatus.RUNNING,
        message=f"Job '{job.job_name}' started. Poll GET /scrape/jobs/{job_id} for status.",
    )


@router.get("/jobs/{job_id}/results")
async def get_results(job_id: str):
    """Get scraped results for a job."""
    job = job_store.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    results = job_store.get_results(job_id)
    return {"job_id": job_id, "status": job.status, "items": results, "count": len(results)}


@router.delete("/jobs/{job_id}")
async def delete_job(job_id: str):
    """Delete a job and its results."""
    if not job_store.get_job(job_id):
        raise HTTPException(status_code=404, detail="Job not found")
    # In production: delete from DB
    return {"message": f"Job {job_id} deleted"}

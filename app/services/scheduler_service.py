"""
Scheduler service — manage recurring scrape jobs via cron expressions.
Uses APScheduler for in-process scheduling.
"""

import uuid
from datetime import datetime
from typing import Optional
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.jobstores.memory import MemoryJobStore
import json
from pathlib import Path


class ScheduledJob:
    def __init__(self, id: str, source: str, category: str, cron_expr: str, enabled: bool = True):
        self.id = id
        self.source = source
        self.category = category
        self.cron_expr = cron_expr
        self.enabled = enabled
        self.created_at = datetime.utcnow().isoformat()
        self.last_run: Optional[str] = None
        self.run_count = 0

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "source": self.source,
            "category": self.category,
            "cron_expr": self.cron_expr,
            "enabled": self.enabled,
            "created_at": self.created_at,
            "last_run": self.last_run,
            "run_count": self.run_count,
        }

    def parse_cron(self) -> dict:
        """Parse a 5-field cron expr into APScheduler CronTrigger kwargs."""
        parts = self.cron_expr.split()
        if len(parts) != 5:
            raise ValueError(f"Invalid cron expr: {self.cron_expr} (need 5 fields)")
        return {
            "minute": parts[0],
            "hour": parts[1],
            "day": parts[2],
            "month": parts[3],
            "day_of_week": parts[4],
        }


class SchedulerService:
    def __init__(self, jobs_file: Path = None):
        self.jobs_file = jobs_file or Path("/app/data/schedules.json")
        self.jobs_file.parent.mkdir(parents=True, exist_ok=True)
        self._scheduler = AsyncIOScheduler(jobstores={"default": MemoryJobStore()})
        self._scheduled_jobs: dict[str, ScheduledJob] = {}
        self._load()

    def _load(self):
        if self.jobs_file.exists():
            try:
                with open(self.jobs_file) as f:
                    data = json.load(f)
                for j in data:
                    job = ScheduledJob(**j)
                    if job.enabled:
                        self._scheduled_jobs[job.id] = job
            except Exception:
                pass

    def _save(self):
        data = [j.to_dict() for j in self._scheduled_jobs.values()]
        with open(self.jobs_file, "w") as f:
            json.dump(data, f, indent=2)

    def add_job(self, source: str, category: str, cron_expr: str, enabled: bool = True) -> ScheduledJob:
        job = ScheduledJob(
            id=str(uuid.uuid4())[:8],
            source=source,
            category=category,
            cron_expr=cron_expr,
            enabled=enabled,
        )
        self._scheduled_jobs[job.id] = job
        self._save()

        if enabled:
            self._register_scheduler_job(job)

        return job

    def _register_scheduler_job(self, job: ScheduledJob):
        """Register job with APScheduler."""
        try:
            cron_kwargs = job.parse_cron()
            trigger = CronTrigger(**cron_kwargs)

            # Define the scrape task (imported from scraper_service)
            async def scrape_task():
                from app.services.scraper_service import ScraperOrchestrator
                # This will be wired to FastAPI background tasks in production
                job.last_run = datetime.utcnow().isoformat()
                job.run_count += 1
                self._save()

            self._scheduler.add_job(scrape_task, trigger, id=job.id, replace=True)
            if not self._scheduler.running:
                self._scheduler.start()
        except Exception as e:
            print(f"Failed to register scheduler job {job.id}: {e}")

    def remove_job(self, job_id: str):
        if job_id in self._scheduled_jobs:
            del self._scheduled_jobs[job_id]
            self._save()
        try:
            self._scheduler.remove_job(job_id)
        except Exception:
            pass

    def list_jobs(self) -> list[dict]:
        return [j.to_dict() for j in self._scheduled_jobs.values()]

    def pause_job(self, job_id: str):
        if job_id in self._scheduled_jobs:
            self._scheduled_jobs[job_id].enabled = False
            self._save()
        try:
            self._scheduler.pause_job(job_id)
        except Exception:
            pass

    def resume_job(self, job_id: str):
        if job_id in self._scheduled_jobs:
            self._scheduled_jobs[job_id].enabled = True
            self._save()
        try:
            self._scheduler.resume_job(job_id)
        except Exception:
            pass

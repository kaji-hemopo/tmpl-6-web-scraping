import uuid
from datetime import datetime
from typing import Optional
from enum import Enum

from app.models.schemas import ScrapeJob, ScrapeResult, JobStatus


class JobStore:
    """In-memory job store. Replace with Redis/Postgres in production."""

    def __init__(self):
        self._jobs: dict[str, ScrapeJob] = {}
        self._results: dict[str, list] = {}

    def create_job(self, job_name: str, **kwargs) -> ScrapeJob:
        job_id = str(uuid.uuid4())[:8]
        job = ScrapeJob(
            id=job_id,
            job_name=job_name,
            created_at=datetime.utcnow(),
            **kwargs,
        )
        self._jobs[job_id] = job
        self._results[job_id] = []
        return job

    def get_job(self, job_id: str) -> Optional[ScrapeJob]:
        return self._jobs.get(job_id)

    def list_jobs(self) -> list[ScrapeJob]:
        return sorted(self._jobs.values(), key=lambda j: j.created_at, reverse=True)

    def update_job(self, job_id: str, **updates) -> Optional[ScrapeJob]:
        job = self._jobs.get(job_id)
        if job:
            for k, v in updates.items():
                if hasattr(job, k):
                    setattr(job, k, v)
        return job

    def add_result(self, job_id: str, result) -> None:
        if job_id in self._results:
            self._results[job_id].append(result)

    def get_results(self, job_id: str) -> list:
        return self._results.get(job_id, [])

    def clear_results(self, job_id: str) -> None:
        self._results[job_id] = []


job_store = JobStore()

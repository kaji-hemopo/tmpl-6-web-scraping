"""
Storage service — persist scrape results to disk (JSON + CSV).
"""

import csv
import json
from datetime import datetime
from pathlib import Path
from typing import Optional
from scrapers.base import JobListing


DATA_DIR = Path("/app/data")
JSON_DIR = DATA_DIR / "results"
CSV_DIR = DATA_DIR / "csv"


class StorageService:
    def __init__(self, data_dir: Path = None):
        self.data_dir = data_dir or DATA_DIR
        self.json_dir = self.data_dir / "results"
        self.csv_dir = self.data_dir / "csv"
        self.json_dir.mkdir(parents=True, exist_ok=True)
        self.csv_dir.mkdir(parents=True, exist_ok=True)

    def save_results(self, filename: str, data: dict) -> Path:
        path = self.json_dir / filename
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return path

    def save_csv(self, job_id: str, listings: list[JobListing]) -> Path:
        path = self.csv_dir / f"{job_id}.csv"
        if not listings:
            return path

        with open(path, "w", newline="", encoding="utf-8") as f:
            if listings:
                writer = csv.DictWriter(f, fieldnames=listings[0].to_dict().keys())
                writer.writeheader()
                for listing in listings:
                    writer.writerow(listing.to_dict())
        return path

    def save_error(self, job_id: str, error: str) -> Path:
        data = {"job_id": job_id, "error": error, "ts": datetime.utcnow().isoformat()}
        return self.save_results(f"{job_id}_error.json", data)

    def load_job(self, job_id: str) -> Optional[dict]:
        json_path = self.get_json_path(job_id)
        if json_path and json_path.exists():
            with open(json_path, encoding="utf-8") as f:
                return json.load(f)
        return None

    def list_jobs(self) -> list[dict]:
        jobs = []
        for p in sorted(self.json_dir.glob("*.json")):
            if "_error" not in p.name:
                stat = p.stat()
                jobs.append({
                    "job_id": p.stem,
                    "filename": p.name,
                    "size_bytes": stat.st_size,
                    "modified_at": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                })
        return sorted(jobs, key=lambda x: x["modified_at"], reverse=True)

    def get_json_path(self, job_id: str) -> Optional[Path]:
        path = self.json_dir / f"{job_id}.json"
        return path if path.exists() else None

    def get_csv_path(self, job_id: str) -> Optional[Path]:
        path = self.csv_dir / f"{job_id}.csv"
        return path if path.exists() else None

    def get_latest_listings(self, source: Optional[str] = None, limit: int = 50) -> list[dict]:
        """Get most recent listings across all jobs."""
        all_listings = []
        for p in sorted(self.json_dir.glob("*.json")):
            if "_error" in p.name:
                continue
            try:
                with open(p, encoding="utf-8") as f:
                    data = json.load(f)
                if source and data.get("source") != source:
                    continue
                all_listings.extend(data.get("listings", []))
            except Exception:
                continue

        # Sort by scraped_at desc
        all_listings.sort(key=lambda x: x.get("scraped_at", ""), reverse=True)
        return all_listings[:limit]

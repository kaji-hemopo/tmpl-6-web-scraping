import csv
import json
from datetime import datetime
from pathlib import Path
from typing import Optional
import pandas as pd

from app.core.config import settings
from app.models.schemas import ScrapeResultItem, ExportFormat


class ExporterService:
    @staticmethod
    def export(
        items: list[ScrapeResultItem],
        format: ExportFormat,
        job_name: str,
    ) -> Optional[str]:
        """Export scraped items to a file and return the file path."""
        if not items:
            return None

        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        safe_name = re.sub(r"\W+", "_", job_name)
        filename = f"{safe_name}_{timestamp}"
        export_dir = Path(settings.EXPORT_DIR)
        export_dir.mkdir(parents=True, exist_ok=True)

        try:
            if format == ExportFormat.JSON:
                out_path = export_dir / f"{filename}.json"
                data = [item.model_dump() for item in items]
                with open(out_path, "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)

            elif format == ExportFormat.CSV:
                out_path = export_dir / f"{filename}.csv"
                rows = []
                for item in items:
                    row = {"url": item.url, "scraped_at": item.scraped_at}
                    row.update(item.data)
                    rows.append(row)
                df = pd.DataFrame(rows)
                df.to_csv(out_path, index=False, encoding="utf-8-sig")

            elif format == ExportFormat.XLSX:
                out_path = export_dir / f"{filename}.xlsx"
                rows = []
                for item in items:
                    row = {"url": item.url, "scraped_at": item.scraped_at}
                    row.update(item.data)
                    rows.append(row)
                df = pd.DataFrame(rows)
                df.to_excel(out_path, index=False)

            return str(out_path)

        except Exception as e:
            return None


import re

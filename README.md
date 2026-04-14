# TMPL-6 — Web Scraper Template

Reusable web scraping SaaS template for データ収集/データ入力 job patterns.

## Listing Triggers
- データ収集, web scraping, スクレイピング, クローラー
- データ取得, API連携, CSV/Excel出力
- 価格調査, 競合調査, 商品データ調査
- 天天変動するPricing,、在庫監視

## Value Range
- Simple scrape → structured data: ¥50-100k
- Recurring scrape (scheduler): ¥100-200k
- Full pipeline with dashboard: ¥150-300k

## Tech Stack
- Python 3.11, requests, BeautifulSoup4, Playwright (JS-rendered pages)
- PostgreSQL + SQLAlchemy async (job storage)
- Redis + Celery (async job processing + scheduling)
- Streamlit dashboard (monitor, export, schedule manager)
- Docker + docker-compose

## Quick Start

```bash
# Local dev
./deploy.sh local

# API docs
open http://localhost:8000/docs

# Dashboard
open http://localhost:8501
```

## Submit a Job

```bash
curl -X POST http://localhost:8000/scrape/jobs \
  -H "Content-Type: application/json" \
  -d '{
    "job_name": "price-monitor",
    "crawl_config": {
      "start_urls": ["https://example.com/products"],
      "crawl_method": "requests",
      "selectors": {
        "product_name": ".product-title",
        "price": ".price"
      },
      "max_depth": 2,
      "follow_links": true
    },
    "export_format": "csv",
    "recurring": false
  }'
```

## Run a Job

```bash
# Start the job
curl -X POST http://localhost:8000/scrape/jobs/{job_id}/run

# Check status
curl http://localhost:8000/scrape/jobs/{job_id}

# Get results
curl http://localhost:8000/scrape/jobs/{job_id}/results
```

## Bid Template

> **データ収集/スクレイピング案件 — お見積もり**
>
> ¥80,000より開始
>
> 対応内容：
> - 対象サイトからのデータ抽出（requests + BeautifulSoup）
> - JS描画が必要な場合はPlaywrightで対応
> - 抽出結果をCSV/JSON/Excelで納品
> - 定期実行が必要な場合はCeleryでスケジュール管理
> - ダッシュボードで実行状況・エクスポート管理
>
> 技術スタック：Python 3.11 / FastAPI / PostgreSQL / Redis / Streamlit / Docker
> 納期：2週間程度
> 保守：月額 ¥20,000より（必要に応じて）

## Files
- `app/core/config.py` — Settings
- `app/models/schemas.py` — Pydantic models
- `app/services/scraper_service.py` — requests + BS4 + Playwright crawler
- `app/services/exporter_service.py` — CSV/JSON/Excel export
- `app/services/job_store.py` — In-memory job store (→ Postgres in prod)
- `app/api/routes.py` — FastAPI endpoints
- `app/main.py` — FastAPI entry point
- `app/dashboard/dashboard.py` — Streamlit monitoring dashboard
- `docker/Dockerfile` — Python 3.11 + Playwright + Chromium
- `docker-compose.yml` — Full stack (API + Worker + Redis + Streamlit + Postgres)
- `requirements.txt`
- `deploy.sh`
- `.env.example`

# TMPL-6 Web Scraping Template

Reusable web scraping SaaS template for recurring データ収集/データ入力 listings.

## Listing Triggers
- データ収集, web scraping, スクレイピング, クローラー
- データ取得, API連携, CSV, Excel出力
- 価格調査, 競合調査, 商品データが repeated across multiple similar listings

## Value Range
- Simple scrape → structured data: ¥50-100k
- Recurring scrape (scheduler): ¥100-200k
- Full pipeline with dashboard: ¥150-300k

## Tech Stack
- Python 3.11, requests, BeautifulSoup4, Playwright (JS-rendered pages)
- PostgreSQL + SQLAlchemy (job queue + results)
- Celery + Redis (async job processing)
- Streamlit dashboard (results viewer, schedule manager, export)
- Docker + docker-compose

## Components
- `app/core/config.py` — Settings (target URLs, crawl rules, export format)
- `app/models/schemas.py` — Pydantic models (ScrapeJob, ScrapeResult, CrawlConfig)
- `app/services/scraper_service.py` — requests + BS4 + Playwright crawler
- `app/services/scheduler_service.py` — Celery beat recurring crawl jobs
- `app/api/routes.py` — FastAPI endpoints (submit job, get results, list jobs)
- `app/main.py` — FastAPI app entry point
- `app/dashboard/dashboard.py` — Streamlit dashboard (monitor + export)
- `docker/Dockerfile` — Python 3.11 + Playwright + Chromium
- `docker-compose.yml` — API + Celery worker + Redis + Streamlit
- `deploy.sh` — local / docker / Railway / Render deploy
- `requirements.txt` — requests, beautifulsoup4, playwright, celery, redis, streamlit, etc.
- `README.md` — Full documentation with bid template

## Status
✅ TMPL-6 = 100% DONE — Ready to fire.

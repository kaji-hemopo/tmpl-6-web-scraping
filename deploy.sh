#!/bin/bash
# TMPL-6 Web Scraper — Deploy to Railway

set -e

echo "Building TMPL-6 Docker image..."
docker build -t tmpl-6-scraper .

echo "Stopping existing container..."
docker rm -f tmpl-6-scraper 2>/dev/null || true

echo "Starting TMPL-6..."
docker run -d \
  --name tmpl-6-scraper \
  -p 8000:8000 \
  -p 8501:8501 \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/uploads:/app/uploads \
  --restart unless-stopped \
  tmpl-6-scraper

echo "TMPL-6 deployed!"
echo "API: http://localhost:8000"
echo "Streamlit UI: http://localhost:8501"

import streamlit as st
import httpx
import pandas as pd
from datetime import datetime

API_BASE = "http://api:8000"


def get_jobs():
    try:
        resp = httpx.get(f"{API_BASE}/scrape/jobs", timeout=5)
        resp.raise_for_status()
        return resp.json()["jobs"]
    except Exception as e:
        st.error(f"Could not connect to API: {e}")
        return []


def get_job(job_id: str):
    try:
        resp = httpx.get(f"{API_BASE}/scrape/jobs/{job_id}", timeout=5)
        resp.raise_for_status()
        return resp.json()
    except:
        return None


def run_job(job_id: str):
    try:
        resp = httpx.post(f"{API_BASE}/scrape/jobs/{job_id}/run", timeout=5)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        return {"error": str(e)}


st.set_page_config(page_title="WebScraper Dashboard", layout="wide")
st.title("🕷️ WebScraper Dashboard")

tab1, tab2, tab3 = st.tabs(["📋 Jobs", "▶️ Run Job", "📊 Monitor"])

with tab1:
    st.header("All Jobs")
    jobs = get_jobs()
    if jobs:
        df = pd.DataFrame([{
            "job_id": j["id"],
            "name": j["job_name"],
            "status": j["status"],
            "items": j["items_extracted"],
            "created": j["created_at"][:16],
            "recurring": "✓" if j["recurring"] else "",
        } for j in jobs])
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No jobs yet. Create one via API: POST /scrape/jobs")

with tab2:
    st.header("Run a Job")
    job_id = st.text_input("Job ID", placeholder="e.g. a1b2c3d4")
    if st.button("▶️ Run Now"):
        if job_id:
            result = run_job(job_id)
            if "error" in result:
                st.error(result["error"])
            else:
                st.success(result.get("message", "Job started"))
        else:
            st.warning("Enter a job ID first")

with tab3:
    st.header("Quick Monitor")
    selected = st.selectbox("Select Job", [j["id"] for j in jobs] if jobs else [])
    if selected:
        job = get_job(selected)
        if job:
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Status", job["status"])
            col2.metric("Pages Crawled", job["pages_crawled"])
            col3.metric("Items Extracted", job["items_extracted"])
            if job["completed_at"]:
                col4.metric("Completed", job["completed_at"][:16])
            if job.get("error_message"):
                st.error(f"Error: {job['error_message']}")
        else:
            st.warning("Could not load job details")
    else:
        st.info("Select a job from the Jobs tab to monitor")

import streamlit as st
import requests
import time
import pandas as pd

API_BASE = "http://api:8000"


def show():
    st.title("▶️ Run Scrape")

    sources = {
        "lancers": {
            "label": "Lancers.jp",
            "categories": {
                "line_bot": "LINE Bot",
                "web_dev": "Web Dev",
                "api_dev": "API Dev",
                "ocr_data": "OCR/Data",
                "scraping": "Scraping/Data Entry",
            },
        },
        "upwork": {
            "label": "Upwork",
            "categories": {
                "bot_dev": "Bot Development",
                "web_dev": "Web Development",
                "data_scraping": "Data Scraping",
                "api_dev": "API Development",
                "python": "Python",
            },
        },
        "coconala": {
            "label": "Coconala",
            "categories": {
                "web_dev": "Web Dev",
                "scraping": "Scraping/Data",
                "bot": "Bots/Automation",
                "api": "API Development",
            },
        },
    }

    tab1, tab2 = st.tabs(["Single Source", "All Sources"])

    with tab1:
        selected_source = st.selectbox("Source", list(sources.keys()), format_func=lambda x: sources[x]["label"])
        selected_cat = st.selectbox("Category", list(sources[selected_source]["categories"].keys()), format_func=lambda x: sources[selected_source]["categories"][x])
        max_pages = st.slider("Max pages", 1, 10, 3)

        if st.button("🚀 Start Scrape", type="primary"):
            with st.spinner(f"Scraping {sources[selected_source]['label']} / {sources[selected_source]['categories'][selected_cat]}..."):
                try:
                    resp = requests.post(
                        f"{API_BASE}/scrape",
                        json={"source": selected_source, "category": selected_cat, "max_pages": max_pages, "export_format": "json"},
                        timeout=10,
                    )
                    data = resp.json()
                    st.success(f"Job started: {data.get('job_id')}")
                    st.info(f"Status: {data.get('status')}")

                    # Poll for results
                    job_id = data.get("job_id")
                    for attempt in range(20):
                        time.sleep(5)
                        result_resp = requests.get(f"{API_BASE}/jobs/{job_id}", timeout=10)
                        if result_resp.status_code == 200:
                            result = result_resp.json()
                            listings = result.get("listings", [])
                            st.success(f"✅ Scrape complete! Found **{len(listings)}** listings.")
                            
                            if listings:
                                df = pd.DataFrame(listings)
                                st.dataframe(df[["title", "url", "budget", "budget_amount", "location"]], use_container_width=True)
                            break
                        elif attempt == 19:
                            st.warning("Still running — check back in a moment.")
                except Exception as e:
                    st.error(f"Error: {e}")

    with tab2:
        st.markdown("Scrape all configured sources sequentially. Takes ~5-10 minutes.")
        if st.button("🚀 Scrape All Sources", type="primary"):
            st.info("All-sources scrape is queued — results appear in /jobs as each completes.")

    st.markdown("---")
    st.subheader("📋 Recent Jobs")
    try:
        resp = requests.get(f"{API_BASE}/jobs", timeout=10)
        if resp.status_code == 200:
            jobs = resp.json()
            if jobs:
                df = pd.DataFrame(jobs)
                st.dataframe(df[["job_id", "modified_at", "size_bytes"]], use_container_width=True)
            else:
                st.info("No scrape jobs yet. Run a scrape above.")
        else:
            st.warning(f"API returned {resp.status_code}")
    except Exception as e:
        st.error(f"Cannot connect to API: {e}")
        st.caption("Make sure TMPL-6 is running with `docker-compose up`")

import streamlit as st
import requests
import time

API_BASE = "http://api:8000"


def show():
    st.title("🔍 Configure Scrapers")
    st.markdown("Select sources and categories to include in scrape jobs.")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Lancers.jp")
        lancers_cats = st.multiselect(
            "Categories",
            options=["line_bot", "web_dev", "api_dev", "ocr_data", "scraping"],
            default=["line_bot", "scraping"],
            format_func=lambda x: {
                "line_bot": "LINE Bot",
                "web_dev": "Web Dev",
                "api_dev": "API Dev",
                "ocr_data": "OCR/Data",
                "scraping": "Scraping/Data Entry",
            }[x],
        )
        st.session_state["lancers_cats"] = lancers_cats

    with col2:
        st.subheader("Upwork")
        upwork_cats = st.multiselect(
            "Categories",
            options=["bot_dev", "web_dev", "data_scraping", "api_dev", "python"],
            default=["bot_dev", "web_dev"],
            format_func=lambda x: {
                "bot_dev": "Bot Development",
                "web_dev": "Web Development",
                "data_scraping": "Data Scraping",
                "api_dev": "API Development",
                "python": "Python",
            }[x],
        )
        st.session_state["upwork_cats"] = upwork_cats

    st.subheader("Coconala")
    coconala_cats = st.multiselect(
        "Categories",
        options=["web_dev", "scraping", "bot", "api"],
        default=["web_dev", "bot"],
        format_func=lambda x: {
            "web_dev": "Web Dev",
            "scraping": "Scraping/Data",
            "bot": "Bots/Automation",
            "api": "API Development",
        }[x],
    )
    st.session_state["coconala_cats"] = coconala_cats

    st.markdown("---")
    st.subheader("Scrape Options")

    col_a, col_b = st.columns(2)
    with col_a:
        max_pages = st.slider("Max pages per source", 1, 10, 3)
    with col_b:
        export_format = st.selectbox("Export format", ["json", "csv"])

    st.session_state["scrape_options"] = {
        "max_pages": max_pages,
        "export_format": export_format,
    }

    st.markdown("---")
    st.info(f"Configured: **{len(lancers_cats)}** Lancers, **{len(upwork_cats)}** Upwork, **{len(coconala_cats)}** Coconala categories.")

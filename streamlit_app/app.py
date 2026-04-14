"""
TMPL-6 Streamlit App — Web Scraping Pipeline UI
"""
import streamlit as st
from pages import Configure, RunScrape, Schedules

st.set_page_config(
    page_title="TMPL-6 Web Scraper",
    page_icon="🕷️",
    layout="wide",
)

PAGES = {
    "Configure Sources": Configure,
    "Run Scrape": RunScrape,
    "Schedules": Schedules,
}

st.sidebar.title("🕷️ TMPL-6 Scraper")
st.sidebar.markdown("**Automated job listing scraper**")
st.sidebar.markdown("---")

selection = st.sidebar.radio("Go to", list(PAGES.keys()))
page = PAGES[selection]
page.show()

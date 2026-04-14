import streamlit as st
import requests
import pandas as pd

API_BASE = "http://api:8000"


def show():
    st.title("⏰ Schedules")
    st.markdown("Set up recurring scrape jobs with cron expressions.")

    st.subheader("Create Schedule")
    col1, col2, col3 = st.columns(3)

    with col1:
        source = st.selectbox("Source", ["lancers", "upwork", "coconala"], format_func=lambda x: x.capitalize())
    with col2:
        category_map = {
            "lancers": ("line_bot", "scraping"),
            "upwork": ("bot_dev", "web_dev"),
            "coconala": ("web_dev", "bot"),
        }
        category = st.selectbox("Category", category_map.get(source, ("",)))

    with col3:
        cron_expr = st.text_input("Cron (5 fields)", "*/20 * * * *", help="minute hour day month weekday")
        st.caption("Current: every 20 min")

    presets = st.selectbox("Preset intervals", ["", "Every 20 min", "Hourly", "Daily 9am JST"])
    if presets == "Every 20 min":
        cron_expr = "*/20 * * * *"
    elif presets == "Hourly":
        cron_expr = "0 * * * *"
    elif presets == "Daily 9am JST":
        cron_expr = "0 9 * * *"  # 9am JST = 0 9 * * * (UTC offset handled by deploy env)

    if st.button("📅 Add Schedule", type="primary"):
        try:
            resp = requests.post(
                f"{API_BASE}/schedule",
                json={"source": source, "category": category, "cron_expr": cron_expr, "enabled": True},
                timeout=10,
            )
            if resp.status_code == 200:
                st.success(f"Schedule created: {resp.json().get('schedule_id')}")
            else:
                st.error(f"Error: {resp.status_code}")
        except Exception as e:
            st.error(f"Cannot connect to API: {e}")

    st.markdown("---")
    st.subheader("Active Schedules")

    try:
        resp = requests.get(f"{API_BASE}/schedules", timeout=10)
        if resp.status_code == 200:
            schedules = resp.json()
            if schedules:
                df = pd.DataFrame(schedules)
                st.dataframe(
                    df[["id", "source", "category", "cron_expr", "enabled", "run_count", "last_run"]],
                    use_container_width=True,
                )

                st.markdown("**Delete schedule:**")
                del_id = st.text_input("Schedule ID")
                if st.button("🗑️ Delete", type="secondary"):
                    try:
                        requests.delete(f"{API_BASE}/schedule/{del_id}", timeout=10)
                        st.success("Deleted")
                        st.rerun()
                    except Exception:
                        pass
            else:
                st.info("No schedules yet. Add one above.")
        else:
            st.warning(f"API returned {resp.status_code}")
    except Exception as e:
        st.error(f"Cannot connect to API: {e}")
        st.caption("Make sure TMPL-6 is running with `docker-compose up`")

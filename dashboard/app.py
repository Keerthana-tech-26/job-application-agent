import streamlit as st
import pandas as pd
import gspread
from google.oauth2.service_account import Credentials

from main import run_pipeline
from tracker.sheets_tracker import clear_sheet
from dashboard.styles import get_css
from dashboard.components import (
    render_header,
    render_sidebar,
    render_metrics,
    render_charts,
    render_job_table,
    render_status_updater,
)

SCOPES = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive"
]

def load_data() -> pd.DataFrame:
    creds = Credentials.from_service_account_file(
        "credentials.json", scopes=SCOPES)
    gc = gspread.authorize(creds)
    sheet = gc.open("Job Applications").sheet1
    data = sheet.get_all_records()
    return pd.DataFrame(data)

# ── App setup ─────────────────────────────────────────────────
st.set_page_config(
    page_title="Job Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)
st.markdown(get_css(), unsafe_allow_html=True)
render_sidebar(run_callback=run_pipeline, clear_callback=clear_sheet)
render_header()
# ── Data ──────────────────────────────────────────────────────
try:
    df = load_data()

    if df.empty:
        st.info("No jobs logged yet. Click **▶ Run Agent Now** in the sidebar.")
        st.stop()
    df["Score_num"] = df["Match Score"].str.replace("%", "").astype(float)
    render_metrics(df)
    st.markdown("<br>", unsafe_allow_html=True)
    render_charts(df)
    st.markdown("<br>", unsafe_allow_html=True)
    render_job_table(df)
    st.markdown("<br>", unsafe_allow_html=True)
    render_status_updater(df)

except Exception as e:
    st.error(f"Could not load data: {e}")
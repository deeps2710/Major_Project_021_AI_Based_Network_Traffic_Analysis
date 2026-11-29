"""Run from the repository root: python -m streamlit run dashboard/app.py."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st
from dashboard.pages import PAGES
from src.inference import ArtifactError, InputError

st.set_page_config(page_title="NetSentinels", layout="wide", initial_sidebar_state="expanded")
st.html("""<style>
h1,h2,h3 {font-weight:600; letter-spacing:-0.02em} p {line-height:1.5}
.st-key-research_stats,.st-key-model_metrics,.st-key-traffic_summary,.st-key-dataset_counts
{background:#FFFFFF; border-radius:4px}
</style>""")
with st.sidebar:
    st.header("NetSentinels")
    st.caption("Network Intrusion Detection and Analysis")
    st.divider()
    page = st.radio("Navigation", list(PAGES), label_visibility="collapsed", key="page")
    st.divider()
    st.caption("CICIDS2017 · saved experiments\n\nLocal offline CSV analysis")
try:
    PAGES[page]()
except (ArtifactError, InputError) as exc:
    st.error(str(exc))
except (OSError, ValueError, KeyError) as exc:
    st.error(f"Unable to read compatible local artifacts or input: {exc}. Check dashboard/README.md for recovery steps; no training was started.")

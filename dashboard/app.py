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
st.html(f"<style>{(ROOT / 'dashboard/style.css').read_text(encoding='utf-8')}</style>")
with st.sidebar:
    st.html('<div class="ns-brand"><div class="ns-brand-mark">NS</div><div>'
            '<div class="ns-brand-name">NetSentinels</div>'
            '<div class="ns-brand-subtitle">Intrusion detection workspace</div>'
            '</div></div>')
    st.divider()
    page = st.radio("Navigation", list(PAGES), label_visibility="collapsed", key="page")
    st.divider()
    st.html('<div class="ns-sidebar-note">CICIDS2017 research evidence<br>'
            'Seven saved detectors · local CSV analysis</div>')
try:
    PAGES[page]()
except (ArtifactError, InputError) as exc:
    st.error(str(exc))
except (OSError, ValueError, KeyError) as exc:
    st.error(f"Unable to read compatible local artifacts or input: {exc}. Check dashboard/README.md for recovery steps; no training was started.")

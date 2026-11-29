"""Small, version-aware caches for trusted local artifacts only."""
import json

import pandas as pd
import streamlit as st

from src.inference import artifact_signature, artifact_paths, load_detector, require_file
from src.paths import ROOT
from dashboard.charts import chart


@st.cache_data(show_spinner=False, max_entries=64)
def _read(relative, signature):
    path = ROOT / relative
    if path.suffix == ".json":
        return json.loads(path.read_text(encoding="utf-8"))
    if path.suffix == ".csv":
        return pd.read_csv(path)
    return path.read_text(encoding="utf-8")


def read(relative):
    return _read(relative, artifact_signature([ROOT / relative]))


@st.cache_resource(show_spinner="Loading saved standard models…", max_entries=7)
def _detector(model, signature):
    return load_detector(model)


def detector(model):
    return _detector(model, artifact_signature(artifact_paths(model)))


@st.cache_data(show_spinner=False, max_entries=32)
def _saved_chart(kind, data, title, columns, renderer_version):
    # Called only with static experimental tables, never uploaded traffic.
    return chart(kind, data, title, columns)


def saved_chart(kind, data, title, columns=None):
    return _saved_chart(kind, data, title, columns, (ROOT / "dashboard/charts.py").stat().st_mtime_ns)


def table(frame, **kwargs):
    st.dataframe(frame, hide_index=True, width="stretch", **kwargs)


def original_image(relative, caption=None):
    st.image(str(require_file(ROOT / relative)), caption=caption, width="stretch")


def page_intro(title, description, context):
    with st.container(key="page_intro"):
        st.html(f'<div class="ns-eyebrow">{context}</div>')
        st.header(title)
        st.caption(description)


def metrics_panel(metrics):
    with st.container(border=True, key="model_metrics"):
        for col, key in zip(st.columns(4), ("accuracy", "precision", "recall", "f1_score")):
            value = metrics.get(key)
            col.metric(key.replace("_", " ").title(), "Unavailable" if value is None else f"{value:.2%}")

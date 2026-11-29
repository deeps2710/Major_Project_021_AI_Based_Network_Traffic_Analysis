# Phase 5 browser verification

Date: 29 November 2026. Actual local Streamlit server: `http://127.0.0.1:8501`.
Browser: Codex in-app Chromium browser. Temporary viewport overrides were reset.

- Observed Overview at 1366×768 and 1920×1080; actual source counts and selected-model metrics.
- Observed Model Comparison at 1366×768 and 1920×1080; seven-row table and real charts.
  Also inspected the combined ROC/PR curves and the selected original confusion
  matrix (31,597 TN, 39 FP, 22 FN, 8,345 TP) below the initial viewport.
- Observed Hybrid Analysis at both sizes; components, weights, thresholds and comparisons.
- Observed Dataset Insights at both sizes; actual filenames/counts and split evidence.
- Observed Traffic Analysis upload form at both sizes and sample analysis at both sizes.
- Clicked Analyze traffic using Provided sample and XGBoost + Isolation Forest.
  Observed 200 rows, 132 benign, 68 malicious, 34.00% malicious share, real execution
  time, score histogram, suspicious-record table and download controls. No accuracy
  was shown for the input-only sample.
- Clicked Download all predictions. The browser wrote
  `netsentinels_xgb_if_predictions.csv` to the normal Downloads directory. The file
  contains 200 rows and 83 columns, and was independently compared with inference
  by `scripts.verify_dashboard`. Its hash is in the verification JSON.

Limitation: the browser automation file chooser returned “No node found for given
backend id” while attaching the sample. This was a browser automation failure;
there is no successful browser-upload claim. Streamlit AppTest uploaded valid and
invalid CSV bytes through the real file-uploader widget, exercised inference,
confirmed labeled metrics and verified the actionable missing-column error.
Manual upload verification steps are in `dashboard/README.md`.

These are observations of the real application, not simulated screenshots.
No screenshots are required from the user until Phase 6. Original chart PNGs and
saved numeric sources are provided for report use.

The first evidence run completed tests and exported figures but printing the
Japanese workspace path exceeded Windows' legacy console encoding. That run's
outputs are preserved. The writer now explicitly uses UTF-8; the subsequent run
completed with exit code 0 and wrote `LATEST.json`. All ten exported images were
regenerated from saved numerical results and had identical SHA-256 hashes.

Requested visual refinement: increased interface/chart typography, white summary
panels, clearer table headings, compact model abbreviations with a legend, a subtle
selected-model row highlight and a six-feature input preview. The refined Overview
and Model Comparison were inspected in the running browser, including the requested
desktop viewport sizes. The subsequent 20-test evidence run passed with unchanged
sample predictions; its figures are in the run referenced by `LATEST.json`.

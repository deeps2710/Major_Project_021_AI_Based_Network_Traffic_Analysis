# NetSentinels offline dashboard

From the repository root, run:

```powershell
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py --server.port 8501
```

Open `http://127.0.0.1:8501`. Keep the terminal and laptop awake while using the app;
Ctrl+C stops the server. It binds only to the local computer. No cloud service,
raw dataset access, preprocessing refit or model training is needed at startup.
Use Python 3.12 and the pinned `requirements-lock.txt` when restoring the environment.

Entry point: `dashboard/app.py`. Sample: `data/samples/dashboard_sample.csv`.
Presentation styles are in `dashboard/style.css`: the sidebar, page headers, metric
panels and controls share a restrained navy/teal design. The styles do not alter saved
metrics, model scores or CSV exports.
The sample contains 200 input-only standard-test rows; its separate label manifest
is used by verification, never silently joined into uploaded-data evaluation.

## Pages

- **Overview:** actual source counts, standard test metrics, distributions and selected model.
- **Traffic Analysis:** upload CSV or select Provided sample, choose a model and click
  Analyze traffic. XGBoost + Isolation Forest is the default. Filter the output by
  label, minimum score and source text; download all or matching records.
- **Model Comparison:** all seven saved standard configurations, ROC/PR curves,
  precision/recall/F1, FPR and selectable original confusion matrices.
- **Hybrid Analysis:** three frozen configurations, all OR/AND/weighted candidates,
  separate held-out DDoS outcomes and saved research findings.
- **Dataset Insights:** eight actual filenames, original/cleaned/sample counts,
  train/validation/test sizes, categories, cleaning and selected features.

## Input and score contract

CSV must be UTF-8, comma-separated, with unique normalized column names and all 77
`input_features` in `results/dataset/standard_feature_schema.json`. Order is arbitrary.
Limits: 20 MiB, 50,000 rows, 150 columns; inference batches contain at most 4,096 rows.
Split larger inputs before uploading. The preview and results table show a bounded
subset; downloads contain all applicable rows and source columns.

Extra fields are excluded from model inputs and preserved with an `input:` prefix.
Whitespace in column names is normalized. Invalid text is rejected; blank/NaN/infinite
values are replaced by saved training medians on retained features. All-empty records,
malformed rows and out-of-range numeric magnitudes are rejected. The fitted standard
preprocessor selects 69 columns, imputes them, and scales only the Autoencoder view.
No statistics or thresholds are estimated from an upload.

Optional ground-truth columns: `Label`, `binary_label`, `actual_binary_label`,
`attack_category`, `original_attack_category` (case-insensitive). Recognized values
are 0/1, BENIGN/Attack/Malicious and the known CICIDS2017 categories. Every supplied
label must be valid; multiple label columns must agree. Otherwise evaluation is
unavailable, while prediction still works. Undefined division metrics use 0;
single-class ROC-AUC is unavailable. Original category strings are retained only
when supplied; binary detectors never infer a specific attack category.

RF/XGBoost scores are model-estimated attack probabilities, not independently
calibrated confidence. Isolation Forest scores are negative `score_samples`;
Autoencoder scores are reconstruction MSE. Hybrid scores use the exact frozen
validation normalization, weights and threshold; they are not probabilities.
All predictions use `score >= threshold`. Normal uploads always use standard
models; held-out models are research evidence only.

Uploads and their predictions remain in session memory, with no shared data cache
or permanent file writes. Only explicit downloads save data. CSV exports escape
formula-like text for spreadsheet safety. Model/static-artifact caches invalidate
when source size or modification time changes. Local model files must be trusted.

## Required artifacts and recovery

- `models/preprocessing/standard.joblib` and the standard JSON feature schema.
- `models/individual/{random_forest,xgboost,isolation_forest,autoencoder}/model.joblib`.
- Individual frozen thresholds and hybrid frozen configurations under `results/`.
- Phase 2 dataset statistics/figures and Phase 3/4 metrics, curves and reports.

Large fitted models and full experiment predictions are intentionally Git-ignored.
A fresh clone can show saved research pages but needs the preserved local models
for inference. Missing files produce a restoration message rather than training.
Restore the completed workspace and pinned environment; do not upload or load
untrusted joblib files. A missing research figure is reported honestly.

## Verification and report assets

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
# With the local server running: save a new immutable verification run.
.\.venv\Scripts\python.exe -m scripts.verify_dashboard
# Redisplay evidence without inference or training.
$phase5Run = (Get-Content results/dashboard/phase5/LATEST.json | ConvertFrom-Json).run
Get-Content "$phase5Run/verification_log.txt"
Get-Content "$phase5Run/verification.json"
# Regenerate original 300-DPI graphs from saved tables and sample scores only.
.\.venv\Scripts\python.exe -m scripts.export_dashboard_figures
```

Verification exercises every page, sample and valid/invalid uploads, all seven
models against saved experimental scores, labels, filters, output CSVs and missing
artifacts. New runs use unique timestamps; earlier evidence is not overwritten.
The renderer uses the restrained dashboard palette and exports original PNGs.
Model confusion matrices and Phase 2 figures remain at their original paths.

Browser QA and its exact scope are recorded in `results/dashboard/phase5/browser_qa.md`.
The browser automation file picker failed to attach the local file; valid/invalid
uploads were verified through Streamlit AppTest's actual file-uploader widget.
The browser sample analysis and prediction CSV download were verified end to end.
For manual upload verification, choose Upload CSV, select the provided sample via
Upload, and click Analyze traffic; expect 200 records, 132 benign and 68 malicious
with the default model. Upload a CSV with `wrong,columns` instead to see the missing
feature error. The report screenshots have already been collected; the retired guides are available in Git history.

Implementation uses supported [Streamlit theme configuration](https://docs.streamlit.io/develop/api-reference/configuration/config.toml)
and [AppTest controls](https://docs.streamlit.io/develop/api-reference/app-testing/testing-element-classes).

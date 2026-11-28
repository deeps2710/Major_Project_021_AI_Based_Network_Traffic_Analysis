# Phase 1 screenshot guide

Capture real output with Windows Snipping Tool (`Win+Shift+S`) and save PNGs into
`report_assets/screenshots/`. No screenshots have been generated for you. Run the
commands below in PowerShell from the NetSentinels repository root. Maximize the
terminal, use a readable font, and include the command and its output. Avoid exposing
unrelated windows or secrets; redact your username if needed and disclose the redaction.

## 1. Cleaned repository structure

```powershell
Get-ChildItem -Force | Where-Object { $_.Name -notin @('.git', '.venv') } | Select-Object Mode, Name
tree src /A /F
tree report_assets /A
```

Use a second capture if needed. Do not run an unfiltered recursive tree over `.venv`.
Suggested filenames: `phase1_01_repository_root.png`, `phase1_01b_source_structure.png`.
Caption: **NetSentinels repository after Phase 1 restructuring, with reusable source,
historical artifacts, research results and future dashboard work separated.**

## 2. Available raw dataset files

```powershell
.\.venv\Scripts\python.exe -m scripts.inspect_data
$rawData = .\.venv\Scripts\python.exe -c "from src.paths import raw_data_dir; print(raw_data_dir())"
Get-ChildItem -LiteralPath $rawData -File -Filter '*.csv' | Select-Object Name, Length
```

The configured source is also shown in local `config/local.json`; the portable
inventory is `results/dataset/availability.json`. `data/raw/` is intentionally empty
because the existing files are referenced externally.
Suggested filename: `phase1_02_raw_dataset_availability.png`.
Caption: **Eight locally available CICIDS2017 CSV files (884,645,759 bytes total),
referenced in place without duplicating raw data into the repository.**

## 3. Python environment and dependency verification

```powershell
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -m scripts.verify_environment
.\.venv\Scripts\python.exe -m pip check
```

Suggested filename: `phase1_03_environment_verification.png`.
Current caption: **Isolated Python 3.12 environment with installed dependencies and
successful dependency consistency check; import verification identifies Windows
Application Control restrictions on native libraries. No training performed.**

After the policy restriction is resolved and every import passes, capture fresh output
and use: **Isolated Python 3.12 environment with verified NumPy, pandas, scikit-learn,
XGBoost, Matplotlib, Streamlit and joblib imports; no training performed.**
Do not use the success caption while the verifier reports `ready: false`.

These screenshots document preparation only. Do not label them as model accuracy,
training completion, GPU acceleration, a working final dashboard, or unseen-attack results.

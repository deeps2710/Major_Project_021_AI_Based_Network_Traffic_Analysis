# NetSentinels: A Hybrid AI-Based Network Intrusion Detection System

Work continues in the [existing repository](https://github.com/deeps2710/Major_Project_021_AI_Based_Network_Traffic_Analysis).
Phase 1 is repository cleanup and environment preparation; no new experiments or dashboard implementation have been performed.
Project deadline: **29 November 2026, afternoon (Asia/Kolkata)**.

## Scope

- Individual models: **Random Forest, XGBoost, Isolation Forest, Autoencoder**.
- Hybrids: **Random Forest + Isolation Forest**, **XGBoost + Isolation Forest**, **Random Forest + Autoencoder**.
- Planned workflow: dataset preparation, preprocessing, EDA, individual training, hybrid evaluation, threshold optimization, unseen attack category evaluation, comparison, final selection, and an offline CSV-based Streamlit dashboard.
- K-Means/MiniBatch K-Means, LOF, browser extensions, live monitoring, and XAI are outside the revised implementation.

## Phase 1 checks (PowerShell, from this directory)

The local `.venv` has all dependencies installed. **Environment blocker:** Windows
Application Control currently blocks native imports for pandas and XGBoost, even
outside the restricted sandbox. `pip check` passes, but import verification returns
exit code 1. Training readiness is not established. Activation is optional:

```powershell
.\.venv\Scripts\python.exe -m scripts.verify_environment
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m scripts.inspect_data
```

For a fresh checkout with Python 3.12 installed:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
```

The current machine's `python` Windows app alias is broken; use `.venv\Scripts\python.exe`.
Resolve the native-library restriction through the machine's approved application
policy or use an approved Python environment, then rerun the checks. No security
settings were changed. Details: `results/dataset/environment.json`.
Raw CSVs stay in their existing external folder, referenced by ignored `config/local.json`.
Other machines can use `data/raw/` or configure `NETSENTINELS_DATA_DIR`; see [data/README.md](data/README.md).

## Layout and status

```text
data/{raw,processed,samples}/        Local datasets; no large data committed
src/{preprocessing,models}/         Retained baseline components
src/{hybrid,evaluation}/            Reserved for later phases
scripts/                           Dataset and environment checks
models/legacy/                     Preserved historical Random Forest
results/{dataset,individual,hybrid,comparison,unseen_attack}/
dashboard/                         Later offline CSV dashboard
report_assets/{archive,figures,tables,screenshots}/
archive/                           Superseded dashboard and environment lock
logs/                              Ignored local verification output
```

The retained Random Forest is a starting point, not the final experimental protocol.
Historical metrics are not new results. Autoencoder work is planned with a small
scikit-learn `MLPRegressor` bottleneck network trained to reconstruct its input on CPU;
no additional deep-learning framework is installed.

See [progress](PROJECT_PROGRESS.md), [experiment index](EXPERIMENT_INDEX.md),
[cleanup audit](CLEANUP_SUMMARY.md), [dataset inventory](DATASET_INVENTORY.md), and
[screenshot instructions](report_assets/SCREENSHOT_GUIDE.md).

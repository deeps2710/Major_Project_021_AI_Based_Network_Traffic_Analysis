# NetSentinels: A Hybrid AI-Based Network Intrusion Detection System

Development continues in the [existing repository](https://github.com/deeps2710/Major_Project_021_AI_Based_Network_Traffic_Analysis).
Phase 2 dataset preparation, preprocessing and EDA are complete. No new detector model has been trained and the final dashboard is not implemented.
Project deadline: 29 November 2026, afternoon (Asia/Kolkata).

## Scope

- Individual models: Random Forest, XGBoost, Isolation Forest, Autoencoder.
- Hybrids: Random Forest + Isolation Forest; XGBoost + Isolation Forest; Random Forest + Autoencoder.
- Subsequent work: model training, hybrid evaluation, validation-only threshold optimization, unseen-attack evaluation, comparison, final selection and an offline CSV Streamlit dashboard.
- K-Means, LOF, browser extensions, live monitoring and XAI are outside the revised implementation.

## Prepared CICIDS2017 data

All eight local CSVs were inspected: **2,830,743 records**, including
2,273,097 BENIGN and 557,646 ATTACK records.
The sampled pool contains **200,000 unique records** across 15 categories
(BENIGN plus 14 attack categories). Original and sampled distributions are reported separately.

| Experiment | Train | Validation | Test | Features |
| --- | ---: | ---: | ---: | ---: |
| standard | 120,000 | 39,997 | 40,003 | 69 |
| unseen_attack | 113,682 | 37,891 | 48,427 | 69 |

**DDoS** is excluded entirely from unseen training and validation.
The two experiments have separate fitted preprocessing objects and split manifests.
Original labels and source coordinates are excluded from model inputs. No test data
is used to fit imputation, scaling or feature selection.

## Reproduce and verify (PowerShell, repository root)

```powershell
.\.venv\Scripts\python.exe -m scripts.prepare_dataset --sample-size 200000 --category-floor 1000
.\.venv\Scripts\python.exe -m scripts.verify_dataset --check-raw
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

For a fresh Python 3.12 environment, create `.venv` and install `requirements-lock.txt`.
The current Windows `python` app alias does not execute; use the virtual-environment
interpreter directly. See [data configuration](data/README.md) for the external raw path.
Raw files are referenced in place, and large processed arrays stay local and Git-ignored.

Preprocessing dependencies import successfully. **Remaining environment blocker:**
Windows Application Control rejects the XGBoost native library. Resolve this through
the machine's approved application policy before XGBoost training; no security settings
were changed. The Phase 2 environment record is `results/dataset/environment_phase2.json`.

## Outputs

- [Preprocessing report](results/dataset/preprocessing_summary.md), [dataset summary](results/dataset/dataset_summary.json), and [verification](results/dataset/phase2_verification.json).
- [EDA figures](results/dataset/figures/) and corresponding `eda_*.csv` source tables.
- Small fitted bundles in `models/preprocessing/`; schemas and protocols in `results/dataset/`.
- Local numeric pool and manifests in `data/processed/phase2/`; compatible sample in `data/samples/dashboard_sample.csv`.
- [Progress](PROJECT_PROGRESS.md), [experiment index](EXPERIMENT_INDEX.md), [dataset inventory](DATASET_INVENTORY.md), [cleanup audit](CLEANUP_SUMMARY.md), and [screenshot guide](report_assets/SCREENSHOT_GUIDE.md).

Exact duplicate groups are kept apart across splits, but file/day-related flow correlation
may remain. Rare-category test supports are small. The retained historical Random Forest
trainer and scores are separate from this new protocol and are not Phase 2 performance results.

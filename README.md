# NetSentinels: A Hybrid AI-Based Network Intrusion Detection System

NetSentinels evaluates offline binary intrusion detection on CICIDS2017 flow CSVs and provides a local Streamlit dashboard for compatible CSV analysis. All six implementation phases are complete. Individual models: Random Forest, XGBoost, Isolation Forest and Autoencoder. Hybrids: RF+IF, XGBoost+IF and RF+AE.

**XGBoost + Isolation Forest is the validation-selected default.** Standard-test F1 is 99.6358%, recall 99.7371% and FPR 0.1233% on 40,003 records. Its improvement over XGBoost alone is small. Random Forest has the highest observed held-out DDoS recall (63.6467%). See [complete results](FINAL_RESULTS.md), [concise findings](RESEARCH_FINDINGS.md), and [final verification](results/final/20261129T095037080664Z/verification.json).

## Run the dashboard

From the repository root, using the existing environment and fitted artifacts:

```powershell
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py --server.port 8501
```

Open <http://127.0.0.1:8501>. Choose **Traffic Analysis → Provided sample → Analyze traffic**. The 200-row sample produces 132 benign and 68 malicious predictions with the default model. For upload, select **Upload CSV** and choose [dashboard_sample.csv](data/samples/dashboard_sample.csv). All seven detectors are selectable.

Pages: **Overview**, **Traffic Analysis**, **Model Comparison**, **Hybrid Analysis**, **Dataset Insights**. The interface provides saved experimental evidence, real inference, filters and CSV downloads. Optional evaluation requires valid labels in the uploaded file. See [dashboard setup, schema, restoration and manual tests](dashboard/README.md).

Inference requires trusted local fitted models, excluded from Git. A clean clone contains research evidence but needs restored models or executed experiments for inference. Inputs require 77 named flow features; saved preprocessing selects 69. Limits are 20 MiB and 50,000 rows. The application does not persist uploads.

## Architecture and repository

CSV → validation → saved training-fitted selection/imputation → individual scorer or hybrid components → frozen fusion/threshold → binary predictions, filters and downloads. AE additionally uses the saved scaler. Research pages read saved results; startup and inference never train detectors.

![Implemented local system](report_assets/figures/system_architecture.png)

| Location | Purpose |
| --- | --- |
| [src](src/) | Paths, preprocessing, models, evaluation and shared inference |
| [scripts](scripts/) | Preparation, experiments, audits and asset regeneration |
| [dashboard](dashboard/) | Five Streamlit pages and presentation helpers |
| [tests](tests/) | Dataset, metric, fusion, inference and dashboard checks |
| [data](data/) | Setup, sample input and raw/processed Phase 2 data in Git LFS |
| [models](models/) | Small fitted preprocessing bundles; ignored detectors |
| [results](results/) | Actual metrics, numerical source tables, logs and figures |
| [report_assets](report_assets/README.md) | Fourteen CSV/Markdown table pairs, 30 original 300-DPI PNGs, three SVG diagrams |
| [archive](archive/) | Recovery references for obsolete code retained in Git history |

[Experiment index](EXPERIMENT_INDEX.md) directly links metrics, graphs, predictions, configuration and logs. [Progress](PROJECT_PROGRESS.md) preserves phase history. Historical scores are separate from the current protocol.

## Installation and data setup

Python 3.12 was used. For a fresh checkout:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
```

The eight CICIDS2017 **MachineLearningCSV** files and four Phase 2 processed files are tracked through Git LFS. After cloning, run `git lfs pull` if the objects were not downloaded automatically. Sizes and SHA-256 hashes are in [the manifest](results/dataset/dataset_manifest.json). Configure `--data-dir`, `NETSENTINELS_DATA_DIR`, or ignored `config/local.json`, in that priority order; otherwise `data/raw/` is used. A local override may still point to the original external copy. Replace this example path with your own only if using an external copy:

```powershell
$env:NETSENTINELS_DATA_DIR = 'D:\datasets\MachineLearningCSV\MachineLearningCVE'
.\.venv\Scripts\python.exe -m scripts.inspect_data
```

See [data setup](data/README.md) and [inventory](DATASET_INVENTORY.md). All eight files were already available; no other dataset was used. The raw scan contains 2,830,743 rows, conflict removal/deduplication leaves 2,520,966 eligible rows, and category-aware sampling retains 200,000 unique rows across BENIGN and 14 attack categories.

| Protocol | Train | Validation | Test | Features |
| --- | ---: | ---: | ---: | ---: |
| Standard | 120,000 | 39,997 | 40,003 | 69 |
| Held-out DDoS | 113,682 | 37,891 | 48,427 | 69 |

Each protocol has separate fitted preprocessing. DDoS is absent from held-out training/validation; 10,530 DDoS records occur only in its test set. Labels/source metadata are not features. [Preprocessing and split controls](results/dataset/preprocessing_summary.md).

## Reproduce or reuse experiments

Run commands from the repository root. **Retain this completed workspace for evidence collection.** Preparation writes fixed Phase 2 destinations: use a separate checkout/archive for fresh preprocessing when preserving existing results. Model commands verify completed artifact hashes and skip fitting; investigate incompatible/incomplete evidence rather than deleting it.

```powershell
# Fresh setup only: prepare the configured raw data.
.\.venv\Scripts\python.exe -m scripts.prepare_dataset --sample-size 200000 --category-floor 1000
# Train/evaluate one individual, or all four; complete fits are reused.
.\.venv\Scripts\python.exe -m scripts.train_individual --model random_forest --experiment standard
.\.venv\Scripts\python.exe -m scripts.train_individual --model all --experiment standard
.\.venv\Scripts\python.exe -m scripts.compare_individual
# Standard hybrid candidates reuse fitted component predictions.
.\.venv\Scripts\python.exe -m scripts.evaluate_hybrids --experiment standard --model all
# Separate held-out DDoS fits and hybrid candidates.
.\.venv\Scripts\python.exe -m scripts.train_individual --model all --experiment unseen_attack
.\.venv\Scripts\python.exe -m scripts.evaluate_hybrids --experiment unseen_attack --model all
.\.venv\Scripts\python.exe -m scripts.compare_phase4
```

Training also evaluates and saves validation/test predictions and metrics. For independent evaluation without retraining, the final audit checks every individual test score, all hybrid candidates/metrics, source hashes, training-only preprocessing and functional tests. It creates a timestamped directory and updates `results/final/LATEST.json` only after success. Full audits require local raw data, arrays, models and per-record predictions.

```powershell
.\.venv\Scripts\python.exe -m scripts.verify_final
# Optional narrower saved-model check:
.\.venv\Scripts\python.exe -m scripts.verify_individual --model xgboost --experiment standard --all-scores
```

Redisplay evidence and regenerate plots without training:

```powershell
Get-Content FINAL_RESULTS.md
Import-Csv results/comparison/phase4/model_comparison.csv | Format-Table model,accuracy,precision,recall,f1_score,false_positive_rate
Import-Csv results/comparison/phase4/unseen_attack_comparison.csv | Format-Table model,unseen_attacks_detected,unseen_attack_recall,false_positive_rate
$audit = (Get-Content results/final/LATEST.json -Raw | ConvertFrom-Json).run
Get-Content "$audit/functional_tests_log.txt" -Tail 8
# Replot from tracked numerical tables, without loading models.
.\.venv\Scripts\python.exe -m scripts.regenerate_phase4_figures
.\.venv\Scripts\python.exe -m scripts.train_individual --model all --regenerate-figures
# Separate report package; choose a new destination on each run.
.\.venv\Scripts\python.exe -m scripts.build_report_assets --output tmp/report_assets_regenerated
# Dashboard charts use saved metrics and compact demo predictions.
.\.venv\Scripts\python.exe -m scripts.export_dashboard_figures
```

The comparison/individual replot commands replace their PNGs with renders of the same saved data. Finalized originals are also preserved under `report_assets/figures/`. The report builder refuses to replace an existing package; dashboard exports use timestamped directories. [Source hashes](report_assets/ASSET_MANIFEST.json) support research-asset verification without retraining. The completed screenshot guides were removed at the user's request; actual screenshots are preserved.

## Evidence and verification

- [results/dataset](results/dataset/): summaries, schemas and EDA numerical tables.
- [results/individual](results/individual/) and [results/hybrid](results/hybrid/): standard experiments.
- [results/unseen_attack](results/unseen_attack/): separate held-out individuals and hybrids.
- [results/comparison/phase4](results/comparison/phase4/): complete comparisons, selection and plots.
- [results/dashboard/phase5](results/dashboard/phase5/): demo predictions, figures and logs; [results/final](results/final/): immutable final audits.
- Full validation/test prediction CSVs stay in experiment folders but are Git-ignored. Detectors stay under `models/individual/` and `models/unseen_attack/individual/`; completion manifests retain hashes.

The final audit passed 21 tests, all individual test scores in both protocols, all 30 hybrid configurations, source hashes and metric/selection recomputation. Dashboard sample scores and labels match direct inference. All five pages and valid/invalid uploads were tested through Streamlit AppTest. Browser layout and sample-download checks passed; browser file-picker automation failed, as recorded in [browser QA](results/dashboard/phase5/browser_qa.md).

## Limits

This is offline academic evaluation with flow-feature CSV input and binary output. Live monitoring, packet feature extraction, browser extensions, XAI, cloud services and backend APIs are outside scope. Exact-duplicate separation does not eliminate related-flow/day correlation. Sampling changes prevalence, rare categories have small supports, and one seed/withheld category cannot establish significance or real-world zero-day detection. Fusion/anomaly scores are not calibrated probabilities. Batch timings exclude preprocessing/loading/I/O. [Full limitations and tradeoffs](FINAL_RESULTS.md).

Changes are published to **`codex/phase-1-cleanup`** for the user's manual integration into `main`, without force-push or history rewriting. Development stops after Phase 6.

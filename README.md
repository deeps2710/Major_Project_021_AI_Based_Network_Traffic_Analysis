# NetSentinels: A Hybrid AI-Based Network Intrusion Detection System

Development continues in the [existing repository](https://github.com/deeps2710/Major_Project_021_AI_Based_Network_Traffic_Analysis).
Phases 1–5 are complete. Four individual detectors and three hybrids have been evaluated on standard and held-out DDoS splits. The local Streamlit dashboard performs real CSV inference with the validation-selected XGBoost + Isolation Forest by default, and supports all seven configurations.
Project deadline: 29 November 2026, afternoon (Asia/Kolkata).

## Launch the offline dashboard

```powershell
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py --server.port 8501
```

Open `http://127.0.0.1:8501`. Choose **Traffic Analysis → Provided sample → Analyze traffic**
for a 200-record demonstration, or upload `data/samples/dashboard_sample.csv`.
The five pages are Overview, Traffic Analysis, Model Comparison, Hybrid Analysis and
Dataset Insights. See [dashboard setup and input requirements](dashboard/README.md).
The existing local fitted models are required for inference and remain Git-ignored.
Current publishing target is **`codex/phase-1-cleanup` only**; the user manually merges
into `main`. Phase 6 is not started.

## Scope

- Individual models: Random Forest, XGBoost, Isolation Forest, Autoencoder.
- Hybrids: Random Forest + Isolation Forest; XGBoost + Isolation Forest; Random Forest + Autoencoder.
- Subsequent work: Phase 6 final project/report integration, when requested.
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

All required imports now pass, including XGBoost; no Windows security settings were changed.
The historical Phase 2 restriction is preserved in its original environment report.
Current evidence: `results/comparison/environment_phase3.json`.

## Phase 3 results

| Model | Precision | Recall | F1 | False positive rate |
| --- | ---: | ---: | ---: | ---: |
| Random Forest | 99.36% | 99.82% | 99.59% | 0.171% |
| XGBoost | 99.52% | 99.73% | 99.62% | 0.126% |
| Isolation Forest | 67.81% | 50.78% | 58.07% | 6.376% |
| Autoencoder | 72.99% | 54.52% | 62.42% | 5.336% |

All thresholds were selected on 39,997 validation records before scoring the same
40,003 test records. Supervised detectors fit 120,000 training records; anomaly
detectors fit 94,909 benign records. The Autoencoder completed 20 epochs and restored
epoch 19 using independent benign-validation MSE. XGBoost's best round was 160 of 160;
early stopping was configured but did not shorten this run.
XGBoost and Autoencoder lead their respective groups by observed test F1; no final
project model is selected in Phase 3. These are standard-split results, not unseen-attack evidence.

```powershell
.\.venv\Scripts\python.exe -m scripts.train_individual --model all
.\.venv\Scripts\python.exe -m scripts.verify_individual
.\.venv\Scripts\python.exe -m scripts.compare_individual
.\.venv\Scripts\python.exe -m scripts.train_individual --model all --regenerate-figures
Get-Content results/comparison/individual_model_comparison.md
```

Completed runs verify and skip fitting. Figure regeneration needs only the tracked compact
tables; full prediction verification needs the local arrays and fitted models.
Individual evidence is in `results/individual/<model>/`; comparison tables and figures
are in `results/comparison/`. Large predictions and fitted models remain locally available
under the experiment and `models/individual/<model>/` directories, excluded from Git.
Each result includes hashes, actual logs, validation/default/optimized metrics, thresholds,
hyperparameters, classification reports and continuous-score curve data.

## Outputs

- [Phase 4 seven-model and held-out results](results/comparison/phase4/phase4_summary.md), [final recommendation](results/comparison/phase4/final_model_selection.md), and [research findings](results/comparison/phase4/research_findings.md).
- [Phase 4 research figures](results/comparison/phase4/figures/), [standard hybrids](results/hybrid/), and [separate held-out experiments](results/unseen_attack/).

- [Preprocessing report](results/dataset/preprocessing_summary.md), [dataset summary](results/dataset/dataset_summary.json), and [verification](results/dataset/phase2_verification.json).
- [EDA figures](results/dataset/figures/) and corresponding `eda_*.csv` source tables.
- Small fitted bundles in `models/preprocessing/`; schemas and protocols in `results/dataset/`.
- Local numeric pool and manifests in `data/processed/phase2/`; compatible sample in `data/samples/dashboard_sample.csv`.
- [Progress](PROJECT_PROGRESS.md), [experiment index](EXPERIMENT_INDEX.md), [dataset inventory](DATASET_INVENTORY.md), [cleanup audit](CLEANUP_SUMMARY.md), and [screenshot guide](report_assets/SCREENSHOT_GUIDE.md).

Exact duplicate groups are kept apart across splits, but file/day-related flow correlation
may remain. Rare-category test supports are small. The retained historical Random Forest
trainer and scores are separate from this new protocol and are not Phase 2 performance results.

## Phase 4 execution and evidence

All three hybrids selected weighted fusion with **0.75 supervised / 0.25 anomaly**
weight using validation only. Every OR, AND and weighted candidate is retained,
including unfavorable outcomes. XGBoost + Isolation Forest achieved **99.6358%**
standard-test F1. Its validation F1 exceeds XGBoost alone by only **0.00596 percentage
points**; this is a small observed difference, not evidence of statistical significance.
Measured combined scoring took **0.212087 s** for 40,003 records, approximately **8.91x**
the earlier XGBoost-only measurement. Preprocessing is excluded from both timings.

The separate experiment freshly fitted preprocessing and four detectors on 113,682
training records, with DDoS absent from training and validation. On 10,530 held-out
DDoS records, Random Forest had the highest observed recall (**63.65%**). XGB + IF
recalled **62.87%**, compared with XGBoost's **61.17%**. This is held-out category
evaluation; it does not establish real-world zero-day detection. The held-out result
did not change the standard validation-based recommendation.

```powershell
# Execute/resume; completed experiments verify and skip fitting.
.\.venv\Scripts\python.exe -m scripts.train_individual --model all --experiment unseen_attack
.\.venv\Scripts\python.exe -m scripts.evaluate_hybrids --experiment standard
.\.venv\Scripts\python.exe -m scripts.evaluate_hybrids --experiment unseen_attack
.\.venv\Scripts\python.exe -m scripts.compare_phase4
# Verify local artifacts and independently recompute evaluation.
.\.venv\Scripts\python.exe -m scripts.verify_individual --experiment unseen_attack
.\.venv\Scripts\python.exe -m scripts.verify_phase4
# Report use: no experiments or models required.
Get-Content results/comparison/phase4/phase4_summary.md
.\.venv\Scripts\python.exe -m scripts.regenerate_phase4_figures
```

Phase 3 results are preserved; Phase 4 comparisons use the separate `phase4/` directory.
Full prediction files and fitted models remain local and Git-ignored. Keep this workspace
for report collection after Phase 6. The [screenshot guide](report_assets/SCREENSHOT_GUIDE.md)
lists commands, original PNGs, expected outputs, captions and report chapters; no screenshots
are needed during implementation. No Phase 4 experiments are incomplete.

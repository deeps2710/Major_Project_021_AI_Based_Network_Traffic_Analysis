# Experiment index

Updated: 29 November 2026. Phases 1 and 2 performed no detector training and created no new model evaluation results.

## Preserved historical experiment

| ID | Model | Evidence | Status |
| --- | --- | --- | --- |
| LEGACY-RF-001 | Random Forest with median imputation | `models/legacy/traffic_model.joblib`; `results/individual/legacy_random_forest/metrics.json` | Historical, not reproduced in Phase 1 |

Original source and artifacts are recoverable at commit
`bad77971d75ec770412a40e8b4c01cbe678e321c` (`train_model.py`,
`models/traffic_model.joblib`, `reports/metrics.json`). The model embeds
scikit-learn version 1.9.1. The preserved metrics report:

- Training/test rows: 48,146 / 12,037; features: 70.
- Accuracy: 0.9969261443881365; attack precision: 0.9907362262311068.
- Attack recall: 0.9912195121951219; attack F1: 0.9909778102901732.
- Confusion matrix: `[[9968, 19], [18, 2032]]`, rows actual and columns predicted, class order BENIGN/ATTACK.

The retained source specifies seed 42, 150 trees, max depth 20, minimum leaf size 2,
balanced class weights, and an 80/20 stratified split. The historical artifacts do
not prove their exact input files, run date, split membership, or source commit at
training time. Current dataset hashes must not be retroactively attributed to this run.
These scores must not be presented as unseen-attack performance or final model selection.

## Experiment destinations

| ID | Individual model / hybrid | Destination |
| --- | --- | --- |
| IND-RF | Random Forest | `results/individual/random_forest/` |
| IND-XGB | XGBoost | `results/individual/xgboost/` |
| IND-IF | Isolation Forest | `results/individual/isolation_forest/` |
| IND-AE | Autoencoder | `results/individual/autoencoder/` |
| HYB-RF-IF | Random Forest + Isolation Forest | `results/hybrid/rf_if/` |
| HYB-XGB-IF | XGBoost + Isolation Forest | `results/hybrid/xgb_if/` |
| HYB-RF-AE | Random Forest + Autoencoder | `results/hybrid/rf_ae/` |

Threshold optimization belongs to validation for these seven configurations;
unseen-category evaluation belongs in `results/unseen_attack/`, and common-split
comparisons in `results/comparison/`. The four individual runs completed in Phase 3. The three standard hybrids and their separately trained held-out counterparts completed in Phase 4.

Each future run must record its ID, time, code commit, environment lock, dataset hashes,
sampling settings, seed, original attack categories, train/validation/test membership,
held-out categories, feature order, fitted preprocessing, model parameters, score
orientation/normalization, threshold selection criterion, metrics, timing, and artifact
paths/checksums. Keep per-row predictions local; commit only useful compact evidence.

## Phase 2 data and preprocessing records (no detector training)

| ID | Preparation | Evidence |
| --- | --- | --- |
| DATA-CIC2017-001 | 2,830,743 raw records; 2,520,966 unique nonconflicting groups; 200,000 sampled records | `results/dataset/dataset_summary.json`, `dataset_distribution.csv`, `data_cleaning_summary.csv`, `dataset_manifest.json` |
| SPLIT-STANDARD-001 | Approximately 60/20/20 category-stratified unique groups | `data/processed/phase2/standard_split_indices.npz`, `models/preprocessing/standard.joblib`, `results/dataset/standard_feature_schema.json` |
| SPLIT-UNSEEN-001 | DDoS absent from train/validation; separate preprocessing | `results/dataset/unseen_attack_protocol.json`, `data/processed/phase2/unseen_attack_split_indices.npz`, `models/preprocessing/unseen_attack.joblib` |

| Experiment | Train | Validation | Test | Features |
| --- | ---: | ---: | ---: | ---: |
| standard | 120,000 | 39,997 | 40,003 | 69 |
| unseen_attack | 113,682 | 37,891 | 48,427 | 69 |

Source files, sizes, SHA-256 values, code hashes, dependency versions and seed 42 are
recorded in `results/dataset/dataset_manifest.json`. Large local arrays/manifests are
reconstructed with `python -m scripts.prepare_dataset`; verify with
`python -m scripts.verify_dataset --check-raw`. Small preprocessing objects and a
dashboard fixture are retained in Git. Figures and `eda_*.csv` data are dataset EDA,
not model performance evidence. The four individual models subsequently completed in Phase 3; the three hybrid combinations subsequently completed in Phase 4.

The held-out category was chosen by a predeclared availability rule before fitting
preprocessing. Unseen test contains benign, known-attack and held-out-attack records.
Do not reuse the standard experiment's fitted objects in the unseen experiment or
use either test split to choose thresholds/hyperparameters.

<!-- PHASE3_RESULTS_START -->
## Phase 3 individual experiments

Each row is updated only after that model's artifacts and figures are saved. No hybrid or dashboard work is included.

| Model | Status | Test F1 | Test FPR | Validation-selected threshold | Fit seconds |
| --- | --- | ---: | ---: | ---: | ---: |
| Random Forest | Completed | 99.59% | 0.17% | 0.35 | 6.50 |
| Isolation Forest | Completed | 58.07% | 6.38% | 0.475617 | 0.49 |
| XGBoost | Completed | 99.62% | 0.13% | 0.7 | 5.84 |
| Autoencoder | Completed | 62.42% | 5.34% | 0.059163439 | 20.13 |

Results: `results/individual/<model>/`. Models and full per-record predictions remain local; compact metrics, curve data, figures and provenance are tracked.
The standard 40,003 test record IDs are identical across models. IF/AE fit only benign training rows; validation labels calibrate their anomaly thresholds.
<!-- PHASE3_RESULTS_END -->

## Phase 3 audit and reproduction

Actual per-model training times, thresholds, fitted populations, feature order, split
ID hashes and package/source versions are recorded in each experiment directory.
`completion.json` inventories the local/tracked artifacts. The source commit field
identifies the Phase 2 parent; source hashes identify the uncommitted code used to fit.
A later documentation-only amendment clarified timing scope without changing numbers.
`results/comparison/phase3_verification.json` records the independent artifact checks.
All four runs used seed 42 and four CPU workers. XGBoost completed its 160-round budget;
Autoencoder completed 20 epochs, selecting epoch 19 by benign-validation MSE.
Phase 2 standard preprocessing was reused unchanged. Anomaly detectors fit benign rows
only; their thresholds use labeled validation, so this is not label-free evaluation.

Redisplay without fitting: `Get-Content results/individual/<model>/training_log.txt`
and `Get-Content results/comparison/individual_model_comparison.md`.
Regenerate plots: `python -m scripts.train_individual --model all --regenerate-figures`
and `python -m scripts.compare_individual`.

<!-- PHASE4_RESULTS_START -->
## Phase 4 persisted experiments

Rows appear after outputs are saved; standard Phase 3 evidence is preserved separately.

| Experiment | Model | Status | Test F1 | Test FPR |
| --- | --- | --- | ---: | ---: |
| standard | Random Forest + Autoencoder | Completed | 99.61% | 0.136% |
| standard | Random Forest + Isolation Forest | Completed | 99.58% | 0.133% |
| standard | XGBoost + Isolation Forest | Completed | 99.64% | 0.123% |
| unseen_attack | Autoencoder | Completed | 69.36% | 2.497% |
| unseen_attack | Isolation Forest | Completed | 61.98% | 4.915% |
| unseen_attack | Random Forest | Completed | 86.92% | 0.168% |
| unseen_attack | XGBoost | Completed | 85.96% | 0.107% |
| unseen_attack | Random Forest + Autoencoder | Completed | 86.90% | 0.126% |
| unseen_attack | Random Forest + Isolation Forest | Completed | 86.89% | 0.120% |
| unseen_attack | XGBoost + Isolation Forest | Completed | 86.65% | 0.120% |

Full configuration and prediction evidence is in each experiment directory. Only validation selects operating settings.
<!-- PHASE4_RESULTS_END -->

## Phase 4 experiment records

| IDs | Population | Evidence |
| --- | --- | --- |
| HYB-RF-IF, HYB-XGB-IF, HYB-RF-AE | Standard, reused Phase 3 components | `results/hybrid/<hybrid>/` |
| UNSEEN-IND-RF, UNSEEN-IND-IF, UNSEEN-IND-XGB, UNSEEN-IND-AE | Fresh fits without DDoS in training/validation | `results/unseen_attack/individual/<model>/` |
| UNSEEN-HYB-RF-IF, UNSEEN-HYB-XGB-IF, UNSEEN-HYB-RF-AE | Reused held-out-experiment components | `results/unseen_attack/hybrid/<hybrid>/` |
| COMP-PHASE4 | Exactly seven primary configurations per experiment | `results/comparison/phase4/` |

Each hybrid retains five candidate configurations; each candidate has validation/test
metrics, predictions, classification reports and continuous ROC/PR source tables.
`frozen_configuration.json` records normalization, original component thresholds,
all weights/thresholds, selection rule, freeze timestamp and component provenance.
`completion.json` hashes local and tracked evidence. Logs and checkpointed individual
fits remain accessible; no Phase 3 result was replaced.

Validation recommendation: XGBoost + Isolation Forest. Descriptive best held-out
DDoS recall: Random Forest. These answer different research questions; the latter
does not influence standard model selection. See `final_model_selection.json`,
`research_findings.md`, `experimental_protocol.md`, and `phase4_verification.json`
in the Phase 4 comparison directory. Nine unit tests and full artifact/metric audits
passed; none of the requested experiments remain incomplete.

## Phase 5 dashboard verification (not new training experiments)

| ID | Purpose | Evidence |
| --- | --- | --- |
| DASH-PIPELINE | All seven standard detectors reproduce saved sample scores and labels | `tests/test_dashboard.py`; immutable `verification_log.txt` runs |
| DASH-UI | Five pages, valid/invalid uploads, label evaluation, filters, downloads and errors | Streamlit AppTest; `results/dashboard/phase5/browser_qa.md` |
| DASH-DEMO | Input-only 200-record sample; separate per-model predictions and settings | `results/dashboard/phase5/<run>/sample_predictions/` |
| DASH-FIGURES | Ten original 300-DPI dashboard figures with source hashes | `results/dashboard/phase5/<run>/figures/` |

Resolve the latest successful `<run>` using `results/dashboard/phase5/LATEST.json`.
Each verification JSON preserves actual counts, inference timings, thresholds,
artifact hashes, test outcomes, server-health response and (when supplied) the
browser-downloaded CSV hash. No upload labels or metrics are invented. Demo counts
are predictions, not test performance estimates; the separate sample label manifest
is used only by the score-parity test. Historic phase evidence remains unchanged.

Redisplay `verification_log.txt` / `verification.json` without running models.
Regenerate all ten figures with `.\.venv\Scripts\python.exe -m scripts.export_dashboard_figures`;
this reads saved tables and demo scores only, creates a new export directory and
does not load or fit models. The actual benchmark metrics remain in the Phase 3/4
directories. The dashboard entry point and input contract are in `dashboard/README.md`.

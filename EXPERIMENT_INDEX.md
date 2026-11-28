# Experiment index

Updated: 28 November 2026. Phases 1 and 2 performed no detector training and created no new model evaluation results.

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

## Planned experiments (not run)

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
comparisons in `results/comparison/`. Reserved paths do not imply completed experiments.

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
not model performance evidence. All seven planned model configurations remain untrained.

The held-out category was chosen by a predeclared availability rule before fitting
preprocessing. Unseen test contains benign, known-attack and held-out-attack records.
Do not reuse the standard experiment's fitted objects in the unseen experiment or
use either test split to choose thresholds/hyperparameters.

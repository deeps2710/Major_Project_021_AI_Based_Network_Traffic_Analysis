# Experiment index

Updated: 28 November 2026. Phase 1 performed no training and created no new model evaluation results.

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

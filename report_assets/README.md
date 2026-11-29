# Research assets

Tables are generated from actual saved experimental outputs. CSV preserves raw fractional rates; Markdown explicitly labels percentage conversions. Figures are original 300-DPI PNGs, not screenshots. Existing experiment files remain unchanged.

## Tables

- [Dataset summary](tables/01_dataset_summary.md) · [CSV](tables/01_dataset_summary.csv)
- [Attack category distribution](tables/02_attack_categories.md) · [CSV](tables/02_attack_categories.csv)
- [Data cleaning accounting](tables/03_data_cleaning.md) · [CSV](tables/03_data_cleaning.csv)
- [Experimental split sizes](tables/04_dataset_splits.md) · [CSV](tables/04_dataset_splits.csv)
- [Executed model and hybrid configurations](tables/05_model_hyperparameters.md) · [CSV](tables/05_model_hyperparameters.csv)
- [Four individual standard-test results](tables/06_individual_results.md) · [CSV](tables/06_individual_results.csv)
- [Three selected hybrid standard-test results](tables/07_hybrid_results.md) · [CSV](tables/07_hybrid_results.csv)
- [All fusion candidates in both protocols](tables/08_fusion_comparison.md) · [CSV](tables/08_fusion_comparison.csv)
- [Seven-model standard-test comparison](tables/09_seven_model_comparison.md) · [CSV](tables/09_seven_model_comparison.csv)
- [Attack-category detection and benign false positives](tables/10_attack_wise_detection.md) · [CSV](tables/10_attack_wise_detection.csv)
- [Held-out DDoS experiment](tables/11_heldout_results.md) · [CSV](tables/11_heldout_results.csv)
- [Validation-only final model selection](tables/12_final_selection.md) · [CSV](tables/12_final_selection.csv)
- [Computational cost accounting](tables/13_computational_cost.md) · [CSV](tables/13_computational_cost.csv)
- [Measured hybrid changes against supervised baselines](tables/14_hybrid_advantages.md) · [CSV](tables/14_hybrid_advantages.csv)

## Original figures and system diagrams

- [dataset_class_distribution.png](figures/dataset_class_distribution.png) — source: `results/dataset/figures/01_benign_vs_malicious.png`
- [dataset_attack_categories.png](figures/dataset_attack_categories.png) — source: `results/dataset/figures/02_attack_categories.png`
- [feature_correlation.png](figures/feature_correlation.png) — source: `results/dataset/figures/04_feature_correlation.png`
- [preprocessing_counts.png](figures/preprocessing_counts.png) — source: `results/dataset/figures/06_preprocessing_record_counts.png`
- [autoencoder_training_validation_loss.png](figures/autoencoder_training_validation_loss.png) — source: `results/individual/autoencoder/training_validation_loss.png`
- [isolation_forest_anomaly_distribution.png](figures/isolation_forest_anomaly_distribution.png) — source: `results/individual/isolation_forest/anomaly_score_distribution.png`
- [autoencoder_reconstruction_distribution.png](figures/autoencoder_reconstruction_distribution.png) — source: `results/individual/autoencoder/reconstruction_error_distribution.png`
- [standard_random_forest_confusion_matrix.png](figures/standard_random_forest_confusion_matrix.png) — source: `results/individual/random_forest/confusion_matrix.png`
- [standard_isolation_forest_confusion_matrix.png](figures/standard_isolation_forest_confusion_matrix.png) — source: `results/individual/isolation_forest/confusion_matrix.png`
- [standard_xgboost_confusion_matrix.png](figures/standard_xgboost_confusion_matrix.png) — source: `results/individual/xgboost/confusion_matrix.png`
- [standard_autoencoder_confusion_matrix.png](figures/standard_autoencoder_confusion_matrix.png) — source: `results/individual/autoencoder/confusion_matrix.png`
- [standard_rf_if_confusion_matrix.png](figures/standard_rf_if_confusion_matrix.png) — source: `results/hybrid/rf_if/confusion_matrix.png`
- [standard_xgb_if_confusion_matrix.png](figures/standard_xgb_if_confusion_matrix.png) — source: `results/hybrid/xgb_if/confusion_matrix.png`
- [standard_rf_ae_confusion_matrix.png](figures/standard_rf_ae_confusion_matrix.png) — source: `results/hybrid/rf_ae/confusion_matrix.png`
- [standard_rf_if_fusion_comparison.png](figures/standard_rf_if_fusion_comparison.png) — source: `results/hybrid/rf_if/fusion_strategy_comparison.png`
- [standard_xgb_if_fusion_comparison.png](figures/standard_xgb_if_fusion_comparison.png) — source: `results/hybrid/xgb_if/fusion_strategy_comparison.png`
- [standard_rf_ae_fusion_comparison.png](figures/standard_rf_ae_fusion_comparison.png) — source: `results/hybrid/rf_ae/fusion_strategy_comparison.png`
- [accuracy_comparison.png](figures/accuracy_comparison.png) — source: `results/comparison/phase4/figures/accuracy_comparison.png`
- [precision_recall_f1_comparison.png](figures/precision_recall_f1_comparison.png) — source: `results/comparison/phase4/figures/precision_recall_f1_comparison.png`
- [combined_roc_curves.png](figures/combined_roc_curves.png) — source: `results/comparison/phase4/figures/combined_roc_curves.png`
- [combined_precision_recall_curves.png](figures/combined_precision_recall_curves.png) — source: `results/comparison/phase4/figures/combined_precision_recall_curves.png`
- [false_positive_rate_comparison.png](figures/false_positive_rate_comparison.png) — source: `results/comparison/phase4/figures/false_positive_rate_comparison.png`
- [false_negative_rate_comparison.png](figures/false_negative_rate_comparison.png) — source: `results/comparison/phase4/figures/false_negative_rate_comparison.png`
- [inference_time_comparison.png](figures/inference_time_comparison.png) — source: `results/comparison/phase4/figures/inference_time_comparison.png`
- [unseen_attack_recall_comparison.png](figures/unseen_attack_recall_comparison.png) — source: `results/comparison/phase4/figures/unseen_attack_recall_comparison.png`
- [known_vs_unseen_recall.png](figures/known_vs_unseen_recall.png) — source: `results/comparison/phase4/figures/known_vs_unseen_recall.png`
- [unseen_recall_vs_false_positive_rate.png](figures/unseen_recall_vs_false_positive_rate.png) — source: `results/comparison/phase4/figures/unseen_recall_vs_false_positive_rate.png`
- [system_architecture.png](figures/system_architecture.png) — source: `scripts/build_report_assets.py`
- [system_preprocessing.png](figures/system_preprocessing.png) — source: `scripts/build_report_assets.py`
- [system_hybrid.png](figures/system_hybrid.png) — source: `scripts/build_report_assets.py`

Insert graphs and diagrams directly in the report. Diagram SVG copies are included. Use [SCREENSHOT_GUIDE.md](SCREENSHOT_GUIDE.md) only for implementation/terminal/dashboard captures. The manifest records source paths and SHA-256 hashes: JSON/CSV/Python sources use CRLF-to-LF normalization for Git checkout portability; PNG hashes use exact bytes. Original experiment files are unchanged. Regenerate a separate package without fitting models: `python -m scripts.build_report_assets --output tmp/report_assets_regenerated`.

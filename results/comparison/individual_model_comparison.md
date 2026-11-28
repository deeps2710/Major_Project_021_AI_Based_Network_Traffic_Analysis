# Individual model comparison

All models use the same standard test records, with ATTACK as the positive class. Thresholds were frozen using validation only.

| Model | Precision | Recall | F1 | ROC-AUC | Average precision | FPR | Fit s | Inference s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Random Forest | 99.36% | 99.82% | 99.59% | 99.99% | 99.98% | 0.171% | 6.502 | 0.083567 |
| XGBoost | 99.52% | 99.73% | 99.62% | 99.99% | 99.97% | 0.126% | 5.841 | 0.023802 |
| Isolation Forest | 67.81% | 50.78% | 58.07% | 80.61% | 59.36% | 6.376% | 0.495 | 0.188585 |
| Autoencoder | 72.99% | 54.52% | 62.42% | 87.27% | 72.43% | 5.336% | 20.132 | 0.075845 |

Strongest supervised detector by observed test F1: **XGBoost**.
Strongest unsupervised detector by observed test F1: **Autoencoder**.
These are descriptive within-group comparisons, not a final overall project-model selection.

CPU workers capped at 4. Training-phase wall time includes fitting, early-stopping/loss monitoring and any in-training checkpoint/history exports; excludes preprocessing and final common joblib serialization. XGBoost includes its native checkpoint export; Autoencoder includes epoch checkpoints. Inference: 1024-record untimed warm-up then median of three full-test scoring passes; excludes preprocessing, loading, thresholding, I/O and plots.

AP is average precision calculated from continuous scores; it is not trapezoidal PR-AUC. IF/AE detectors fit benign training rows only, with validation-label-calibrated thresholds. Their Phase 2 scaler/imputer was fitted on the full standard training partition and is reused unchanged.

Limitations: Residual capture/day correlation despite exact-duplicate separation; Small rare-category test supports; Thresholds are validation-calibrated, including anomaly detectors; Single seed and fixed split; timing depends on this machine and workload; Standard-split results do not measure held-out-category performance.

Regenerate comparison tables/figures with `python -m scripts.compare_individual`; no retraining or large local model artifacts are required.

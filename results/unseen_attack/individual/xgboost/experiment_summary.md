# XGBoost individual experiment

Completed on the prepared unseen_attack split; ATTACK is the positive class. This file reports overall individual metrics; category-specific held-out results are reported separately in Phase 4.

- Detector training records: 113,682; validation: 37,891; test: 48,427; features: 69.
- Fit population: all labeled unseen_attack training records.
- Optimized threshold: 0.75, chosen exclusively by validation F1, then lower FPR and higher recall.
- Test accuracy: 91.4449%; precision: 99.7326%; recall: 75.5286%; F1: 85.9593%.
- ROC-AUC: 99.5321%; average precision: 99.0390%. Average precision is not trapezoidal PR-AUC.
- Test FPR: 0.1075%; FNR: 24.4714%.
- Fit time: 9.893 s; median scoring time: 0.043448 s; throughput: 1,114,607.0 records/s.
- Reference threshold (default): 0.5; reference test F1: 86.6185%.

CPU workers capped at 4. Training-phase wall time includes fitting, early-stopping/loss monitoring and any in-training checkpoint/history exports; excludes preprocessing and final common joblib serialization. XGBoost includes its native checkpoint export; Autoencoder includes epoch checkpoints. Inference: 1024-record untimed warm-up then median of three full-test scoring passes; excludes preprocessing, loading, thresholding, I/O and plots.

Preprocessing: `models/preprocessing/unseen_attack_phase4.joblib`, fitted on this experiment's training rows only. IF/AE detector fitting uses benign rows only; validation labels are used to calibrate anomaly thresholds, so this is not a label-free end-to-end evaluation. The Autoencoder also uses independent benign validation for early stopping. No test labels influence training, early stopping or threshold selection.

Full predictions and fitted detectors are retained locally and ignored by Git. Their hashes are in completion.json. Compact curve tables, histograms, metrics, training history and provenance are tracked. Figures can be regenerated without models/prediction files using:

```powershell
.\.venv\Scripts\python.exe -m scripts.train_individual --model xgboost --experiment unseen_attack --regenerate-figures
```

To execute/resume this experiment, omit `--regenerate-figures`. A completed run is verified and skipped; a saved training checkpoint avoids refitting. Related-flow/day correlation may remain despite exact duplicate separation. Rare-category supports are small, and standard-split results do not establish unseen-attack performance or final system selection.

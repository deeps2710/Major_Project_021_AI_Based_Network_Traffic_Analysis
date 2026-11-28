# Autoencoder individual experiment

Completed on the prepared unseen_attack split; ATTACK is the positive class. This file reports overall individual metrics; category-specific held-out results are reported separately in Phase 4.

- Detector training records: 94,909; validation: 37,891; test: 48,427; features: 69.
- Fit population: benign training records only.
- Optimized threshold: 0.122644253759, chosen exclusively by validation F1, then lower FPR and higher recall.
- Test accuracy: 82.9723%; precision: 92.1975%; recall: 55.5953%; F1: 69.3639%.
- ROC-AUC: 88.6058%; average precision: 84.0596%. Average precision is not trapezoidal PR-AUC.
- Test FPR: 2.4972%; FNR: 44.4047%.
- Fit time: 19.964 s; median scoring time: 0.091992 s; throughput: 526,428.5 records/s.
- Reference threshold (training_benign_99th_percentile_reference): 0.23803058641; reference test F1: 64.8271%.

CPU workers capped at 4. Training-phase wall time includes fitting, early-stopping/loss monitoring and any in-training checkpoint/history exports; excludes preprocessing and final common joblib serialization. XGBoost includes its native checkpoint export; Autoencoder includes epoch checkpoints. Inference: 1024-record untimed warm-up then median of three full-test scoring passes; excludes preprocessing, loading, thresholding, I/O and plots.

Preprocessing: `models/preprocessing/unseen_attack_phase4.joblib`, fitted on this experiment's training rows only. IF/AE detector fitting uses benign rows only; validation labels are used to calibrate anomaly thresholds, so this is not a label-free end-to-end evaluation. The Autoencoder also uses independent benign validation for early stopping. No test labels influence training, early stopping or threshold selection.

Full predictions and fitted detectors are retained locally and ignored by Git. Their hashes are in completion.json. Compact curve tables, histograms, metrics, training history and provenance are tracked. Figures can be regenerated without models/prediction files using:

```powershell
.\.venv\Scripts\python.exe -m scripts.train_individual --model autoencoder --experiment unseen_attack --regenerate-figures
```

To execute/resume this experiment, omit `--regenerate-figures`. A completed run is verified and skipped; a saved training checkpoint avoids refitting. Related-flow/day correlation may remain despite exact duplicate separation. Rare-category supports are small, and standard-split results do not establish unseen-attack performance or final system selection.

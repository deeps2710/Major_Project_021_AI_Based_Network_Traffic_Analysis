# Isolation Forest individual experiment

Completed on the prepared unseen_attack split; ATTACK is the positive class. This file reports overall individual metrics; category-specific held-out results are reported separately in Phase 4.

- Detector training records: 94,909; validation: 37,891; test: 48,427; features: 69.
- Fit population: benign training records only.
- Optimized threshold: 0.492860235086, chosen exclusively by validation F1, then lower FPR and higher recall.
- Test accuracy: 79.1273%; precision: 84.1213%; recall: 49.0620%; F1: 61.9771%.
- ROC-AUC: 80.7294%; average precision: 71.4448%. Average precision is not trapezoidal PR-AUC.
- Test FPR: 4.9153%; FNR: 50.9380%.
- Fit time: 1.252 s; median scoring time: 0.690867 s; throughput: 70,096.0 records/s.
- Reference threshold (default): 0.5; reference test F1: 58.3528%.

CPU workers capped at 4. Training-phase wall time includes fitting, early-stopping/loss monitoring and any in-training checkpoint/history exports; excludes preprocessing and final common joblib serialization. XGBoost includes its native checkpoint export; Autoencoder includes epoch checkpoints. Inference: 1024-record untimed warm-up then median of three full-test scoring passes; excludes preprocessing, loading, thresholding, I/O and plots.

Preprocessing: `models/preprocessing/unseen_attack_phase4.joblib`, fitted on this experiment's training rows only. IF/AE detector fitting uses benign rows only; validation labels are used to calibrate anomaly thresholds, so this is not a label-free end-to-end evaluation. The Autoencoder also uses independent benign validation for early stopping. No test labels influence training, early stopping or threshold selection.

Full predictions and fitted detectors are retained locally and ignored by Git. Their hashes are in completion.json. Compact curve tables, histograms, metrics, training history and provenance are tracked. Figures can be regenerated without models/prediction files using:

```powershell
.\.venv\Scripts\python.exe -m scripts.train_individual --model isolation_forest --experiment unseen_attack --regenerate-figures
```

To execute/resume this experiment, omit `--regenerate-figures`. A completed run is verified and skipped; a saved training checkpoint avoids refitting. Related-flow/day correlation may remain despite exact duplicate separation. Rare-category supports are small, and standard-split results do not establish unseen-attack performance or final system selection.

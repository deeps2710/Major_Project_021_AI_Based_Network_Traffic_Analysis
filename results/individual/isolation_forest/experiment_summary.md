# Isolation Forest individual experiment

Completed on the prepared standard split; ATTACK is the positive class. No hybrid or unseen-category performance is measured here.

- Detector training records: 94,909; validation: 39,997; test: 40,003; features: 69.
- Fit population: benign training records only.
- Optimized threshold: 0.475617003529, chosen exclusively by validation F1, then lower FPR and higher recall.
- Test accuracy: 84.6637%; precision: 67.8104%; recall: 50.7828%; F1: 58.0742%.
- ROC-AUC: 80.6087%; average precision: 59.3601%. Average precision is not trapezoidal PR-AUC.
- Test FPR: 6.3756%; FNR: 49.2172%.
- Fit time: 0.495 s; median scoring time: 0.188585 s; throughput: 212,122.2 records/s.
- Reference threshold (default): 0.5; reference test F1: 55.5035%.

CPU workers capped at 4. Training-phase wall time includes fitting, early-stopping/loss monitoring and any in-training checkpoint/history exports; excludes preprocessing and final common joblib serialization. XGBoost includes its native checkpoint export; Autoencoder includes epoch checkpoints. Inference: 1024-record untimed warm-up then median of three full-test scoring passes; excludes preprocessing, loading, thresholding, I/O and plots.

The saved Phase 2 standard preprocessor is reused without refitting. IF/AE detector fitting uses benign rows only; validation labels are used to calibrate anomaly thresholds, so this is not a label-free end-to-end evaluation. The Autoencoder also uses independent benign validation for early stopping. No test labels influence training, early stopping or threshold selection.

Full predictions and fitted detectors are retained locally and ignored by Git. Their hashes are in completion.json. Compact curve tables, histograms, metrics, training history and provenance are tracked. Figures can be regenerated without models/prediction files using:

```powershell
.\.venv\Scripts\python.exe -m scripts.train_individual --model isolation_forest --regenerate-figures
```

To execute/resume this experiment, omit `--regenerate-figures`. A completed run is verified and skipped; a saved training checkpoint avoids refitting. Related-flow/day correlation may remain despite exact duplicate separation. Rare-category supports are small, and standard-split results do not establish unseen-attack performance or final system selection.

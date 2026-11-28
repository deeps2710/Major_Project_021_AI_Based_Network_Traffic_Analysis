# Phase 2 fitted preprocessing

`standard.joblib` and `unseen_attack.joblib` are small, separately fitted preprocessing
bundles. Each contains a training-only feature mask, median imputer, StandardScaler,
ordered input/output schemas and a hash of its final training record IDs. No detector
model is stored here. These compact research artifacts are deliberately tracked.

Use the unscaled imputed view for tree models and Isolation Forest, and the standardized
view for the Autoencoder. See `src.preprocessing.dataset.transform` and the schema JSONs
under `results/dataset/`. Never substitute the standard bundle into the unseen experiment.
The local sampled numeric matrix and split indices are reproducible using
`python -m scripts.prepare_dataset`; verify them with `python -m scripts.verify_dataset`.

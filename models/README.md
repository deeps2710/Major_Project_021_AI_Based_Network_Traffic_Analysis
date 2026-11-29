# Model artifacts

`legacy/traffic_model.joblib` is the preserved historical Random Forest pipeline.
It is deliberately retained as a small existing tracked research artifact (5,852,442 bytes).
Its provenance and limitations are in `EXPERIMENT_INDEX.md`.

Current fitted detectors are local and ignored by Git under `individual/` and
`unseen_attack/individual/`. Small fitted preprocessing bundles under `preprocessing/`
are tracked. The dashboard loads the standard detectors; experiments use their own
preprocessing. Use `python -m scripts.train_individual --model all` for the current
training protocol. The obsolete baseline trainer was removed after project completion; its historical
source remains in Git history.
Use only trusted joblib/pickle artifacts.

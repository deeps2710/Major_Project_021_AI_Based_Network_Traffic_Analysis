# Model artifacts

`legacy/traffic_model.joblib` is the preserved historical Random Forest pipeline.
It is deliberately retained as a small existing tracked research artifact (5,852,442 bytes).
Its provenance and limitations are in `EXPERIMENT_INDEX.md`.

Future model files are ignored by Git. The retained trainer writes to
`models/random_forest/traffic_model.joblib`, so it cannot overwrite the historical model.
Use only trusted joblib/pickle artifacts. No model was trained in Phase 1.

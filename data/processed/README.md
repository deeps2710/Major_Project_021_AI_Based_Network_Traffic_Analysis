# Reproducible Phase 2 local data

`phase2/features.npy` contains the sampled, cleaned numeric values once in float64.
NaNs remain here until an experiment's training-fitted imputer is applied. Original
labels, binary labels, source filenames, source row numbers and feature-group hashes
are in `phase2/metadata.csv.gz`, in exactly the same row order.

`phase2/standard_split_indices.npz` and `phase2/unseen_attack_split_indices.npz` contain
int32 `train`, `validation` and `test` row indices. The two experiments have separate
preprocessing objects under `models/preprocessing/` and must not exchange them.
These four files are tracked through Git LFS at the user's request. Run `git lfs pull`
if a clone contains only LFS pointers. The parameters and raw hashes in
`results/dataset/dataset_manifest.json` also allow reconstruction with
`python -m scripts.prepare_dataset` in a separate checkout.
Run `python -m scripts.verify_dataset --check-raw` to check the persisted artifacts.

The temporary SQLite duplicate index stores coordinates and counts only and is removed
after a successful run. It is safe for the preparation script to recreate its own
`phase2/inspection.sqlite` after an interrupted run. Original raw datasets are never changed.

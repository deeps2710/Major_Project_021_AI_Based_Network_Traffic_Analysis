# Dataset configuration

The repository documents CICIDS2017 flow CSVs. All eight documented files were found
locally during Phase 1; see `../DATASET_INVENTORY.md` and
`../results/dataset/availability.json` for observed sizes and checksums.
Original source reference: [UNB CICIDS2017](https://www.unb.ca/cic/datasets/ids-2017.html).

- `raw/`: the eight original CSV inputs, now committed through Git LFS.
- `processed/`: the four Phase 2 arrays/metadata/split files, now committed through Git LFS.
- `samples/`: subsequent-phase small reproducible demonstration inputs; ignored by default.

No dataset was downloaded, copied, modified or deleted during Phase 1.
The raw files were copied into `data/raw/` after Phase 6 at the user's request and
verified byte for byte against the Phase 2 source manifest. Keep the original external
files in place on this machine. The ignored
`config/local.json` points to `%USERPROFILE%\Downloads\MachineLearningCSV\MachineLearningCVE`.

For another machine, either place CSVs beneath `data/raw/` or set a session override:

```powershell
$env:NETSENTINELS_DATA_DIR = Join-Path $HOME 'Downloads\MachineLearningCSV\MachineLearningCVE'
.\.venv\Scripts\python.exe -m scripts.inspect_data
```

Alternatively create `config/local.json` with `{"raw_data_dir": "data/raw"}` or
your own external path. Relative paths are resolved against the repository root.
Resolution order: inspector `--data-dir`, environment variable, local config, `data/raw/`.

To regenerate availability evidence without preprocessing or training:

```powershell
.\.venv\Scripts\python.exe -m scripts.inspect_data --sha256 --output results/dataset/availability.json
```

The check reads headers and at most five rows per file, and optionally streams each
file to compute SHA-256. It does not establish total row counts, full attack coverage,
missing-value rates, encoding consistency across all rows, or scientific validity.
That availability command remains intentionally lightweight. Phase 2 now performs
the full audit, cleaning, category-aware sampling, splitting and EDA:

```powershell
.\.venv\Scripts\python.exe -m scripts.prepare_dataset --sample-size 200000 --category-floor 1000
.\.venv\Scripts\python.exe -m scripts.verify_dataset --check-raw
```

Detailed findings are in `results/dataset/preprocessing_summary.md` and
`dataset_summary.json`. The sampled numeric pool is stored once locally beneath
`data/processed/phase2/`, with separate standard/unseen index manifests. Small fitted
preprocessors and the dashboard sample are tracked. The Phase 2 numeric pool,
metadata and split indices are now also tracked with Git LFS;
their sizes and SHA-256 values match `results/dataset/dataset_manifest.json`.
Use `git lfs pull` after cloning if Git LFS objects were not downloaded automatically.
See `data/processed/README.md` and `data/samples/README.md` for their formats.

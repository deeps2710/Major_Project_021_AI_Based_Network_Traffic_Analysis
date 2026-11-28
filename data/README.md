# Dataset configuration

The repository documents CICIDS2017 flow CSVs. All eight documented files were found
locally during Phase 1; see `../DATASET_INVENTORY.md` and
`../results/dataset/availability.json` for observed sizes and checksums.
Original source reference: [UNB CICIDS2017](https://www.unb.ca/cic/datasets/ids-2017.html).

- `raw/`: original immutable inputs, or leave empty when using an external folder.
- `processed/`: subsequent-phase transformed data and split manifests; ignored by Git.
- `samples/`: subsequent-phase small reproducible demonstration inputs; ignored by default.

No dataset was downloaded, copied, modified or deleted during Phase 1.
Keep the existing external files in place on this machine. The ignored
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
Those are dataset preparation/EDA tasks for the next phase.

# CICIDS2017 preprocessing and EDA

Seed: 42. Raw records: 2,830,743; BENIGN: 2,273,097; ATTACK: 557,646.
After conflict removal and deduplication: 2,520,966 unique groups. Sampled: 200,000.
Raw numeric features: 78; candidate features: 77.
Missing values: 1,358; nonnumeric: 0; infinity: 4,376.

## Cleaning and sampling

All recognized CICIDS2017 CSVs are scanned in chunks. UTF-8 is validated over every byte; CP1252 is used only when UTF-8 decoding fails. Original labels and 1-based data-row/source-file coordinates are stored separately from numeric inputs.
Numeric conversion canonicalizes missing, invalid and infinite values to NaN. No row is discarded solely for missing features. Feature hashes use ordered float64 values with canonical NaN and signed zero, excluding labels and source metadata.
Conflicting-category records removed: 7,020 in 698 feature groups. Nonconflicting redundant records removed: 302,757.
Duplicate counts describe normalized numerical records, not literal text-line duplicates. Groups with different attack categories are removed entirely, including attack-versus-attack conflicts. Remaining groups retain the first source coordinate, then category-aware priority sampling considers groups from all files.
Sampling gives each category up to 1,000 records first (retaining all smaller categories), then distributes remaining capacity proportionally with largest remainders. SHA256(seed || group hash) selects records reproducibly within each category. Sample proportions therefore differ intentionally from the original population.
Alias columns removed only after full-data equality verification: ['Fwd Header Length.1']. Identifiers found and excluded: [].
Destination Port and other network measurements are retained unless all-missing or constant in training. Training-only feature decisions are recorded for each experiment in feature_list.csv.

## Splits and leakage controls

Unique feature groups are stratified by attack category into approximately 60/20/20 partitions with seed 42. The flow CSVs lack reliable timestamp/host/session identifiers. Whole-file/day holdout would put some attack categories in only one split; no temporal independence is claimed. Residual related-flow/day correlation remains a limitation.
Each experiment fits its own feature mask, median imputer and StandardScaler using training rows only. Trees and Isolation Forest receive the imputed unscaled view; the Autoencoder uses the standardized view. The saved scaler is also available for explicitly documented later experiments.
If training-only transformations collapse rows, duplicate/conflicting training groups are cleaned and preprocessing refitted on the smaller training set. Validation and test rows never decide this fit. Evaluation duplicates are excluded in train > validation > test order. Raw, imputed and scaled exact feature overlap is verified to be zero.
Held-out category: **DDoS**. Chosen from availability before any preprocessing fit. All its sampled records go only to unseen test, subject to duplicate exclusion; train/validation contain none. Known categories retain their own 60/20/20 allocation, so overall unseen ratios differ from 60/20/20.
The two experiments share a source sample but use separate manifests and separately fitted objects. Standard fitted artifacts and any test-driven decisions must not be reused in the unseen protocol. Tune thresholds/hyperparameters only on validation; reserve test evaluation for later phases.

## Actual experiment sizes

| Experiment | Train | Validation | Test | Features |
| --- | ---: | ---: | ---: | ---: |
| standard | 120,000 | 39,997 | 40,003 | 69 |
| unseen_attack | 113,682 | 37,891 | 48,427 | 69 |

## Artifacts and reproduction

`data/processed/phase2/features.npy` stores the sampled numeric inputs once. `metadata.csv.gz` stores labels/provenance, and each `*_split_indices.npz` maps rows into its experiment splits. Large local artifacts are Git-ignored and reproducible from source hashes and parameters in dataset_manifest.json.
`models/preprocessing/` contains small fitted preprocessing objects. `*_feature_schema.json` records expected ordering and training provenance. `data/samples/dashboard_sample.csv` contains 200 or fewer input-only rows; its separate manifest contains labels. No detector model was trained.
Six 300-DPI PNGs are in `results/dataset/figures/`. Every chart has an `eda_*.csv` numerical source table; correlation uses only standard training rows and a fixed manageable feature subset.

```powershell
.\.venv\Scripts\python.exe -m scripts.prepare_dataset --sample-size 200000 --category-floor 1000
.\.venv\Scripts\python.exe -m scripts.verify_dataset
```

Raw data is referenced in place through config/local.json, NETSENTINELS_DATA_DIR, or --data-dir. No new dataset downloads or raw-data copies are needed. A full rerun rewrites Phase 2 artifacts only; historical models/results are separate.

Minority categories and original label distributions are explicitly recorded. Very small category-specific test supports are unsuitable for strong performance claims. Held-out category absence in standard or unseen partitions is recorded in dataset_summary.json; intentional absence from unseen train/validation is not a data error.

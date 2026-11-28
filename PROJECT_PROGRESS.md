# NetSentinels project progress

Updated: 28 November 2026 (Asia/Kolkata). Deadline: 29 November 2026, afternoon.

## Phase 1: completed and pushed

The existing repository was fetched into the supplied empty workspace, then reorganized
without losing user changes, datasets, historical metrics, models or academic artifacts.
Cleanup was committed and pushed as `bf54f02` on `codex/phase-1-cleanup` after authorization.
See `CLEANUP_SUMMARY.md` and the preserved Phase 1 evidence in `results/dataset/`.

## Phase 2: completed

- Inspected every record in all eight available CICIDS2017 CSVs. No other datasets were used or downloaded.
- Raw records: **2,830,743**; BENIGN: **2,273,097**; ATTACK: **557,646**.
- Detected **308,381** redundant normalized labeled records. Removed **7,020** records in conflicting-category feature groups and **302,757** nonconflicting redundant records. These removal counts are disjoint; the initial duplicate diagnostic is not an additional removal step.
- Eligible unique records: **2,520,966**. Reproducible category-aware sample: **200,000**, with a minority floor of 1,000 or all available records for smaller categories.
- Missing values: **1,358**; nonnumeric values: **0**; infinite values: **4,376**. Missing/invalid/infinite feature values are handled by training-fitted median imputation.
- Preserved original labels, normalized categories, binary labels, source filenames, source row numbers and group hashes outside model inputs.
- Normalized the pre-existing malformed separator in the three known Web Attack labels while retaining original strings. Unknown categories still cause an explicit error.
- Removed the repeated header-length feature only after checking equality across every raw record; other all-missing/constant feature decisions use training data alone.
- Prepared standard and unseen manifests, separate imputation/scaling objects and expected input schemas. Verified zero raw, imputed or scaled exact-feature overlap across each experiment's splits.
- Selected **DDoS** from availability before preprocessing fitting or model analysis; unseen train/validation contain zero records of this category. Unseen test retains **10,530** held-out records.
- Generated six 300-DPI EDA figures with numerical source tables, and an input-only dashboard sample with a separate label manifest.
- Verified persisted data, raw hashes, code hashes, training-only statistics, binary labels, feature ordering, category counts and report arithmetic. Synthetic regression and end-to-end smoke checks passed.

| Experiment | Train | Validation | Test | Features |
| --- | ---: | ---: | ---: | ---: |
| standard | 120,000 | 39,997 | 40,003 | 69 |
| unseen_attack | 113,682 | 37,891 | 48,427 | 69 |

## Important limitations

The CSV feature set lacks reliable host/session/timestamp identifiers. Splitting groups
of identical numerical records prevents exact duplicates across partitions; it does
not establish independence of related flows from the same capture/day. Whole-file
splits would sacrifice known-category coverage because some attacks occur in one file.

Minority categories have very small validation/test supports; consult `split_summary.csv`
before making category-specific claims. Sampling intentionally changes the original
class proportions. Conflicting duplicate groups are excluded rather than assigned a
convenient label. Raw duplicate counts refer to normalized numeric records, not literal
CSV byte equality. Float64 avoids additional rounding collisions during preparation.

Standard and unseen experiments share a sampled source pool but have different split
manifests and independently fitted preprocessing. Do not transfer standard fitted
objects or test-selected settings into the unseen experiment. Test data is reserved
for final evaluation; threshold and hyperparameter selection belong to validation.

## Environment

Python 3.12.10 and the pinned preprocessing/plotting dependencies work. The earlier
pandas import restriction no longer reproduces. **XGBoost remains blocked by Windows
Application Control** (`results/dataset/environment_phase2.json`). No Windows security
settings were changed. This does not block completed Phase 2, but must be resolved
before XGBoost training. Use `.venv/Scripts/python.exe`, since the global Windows app
alias is broken. CPU Autoencoder work can use the existing scikit-learn MLPRegressor.

## Remaining phases (not started)

| Work | Status |
| --- | --- |
| Random Forest, XGBoost, Isolation Forest, Autoencoder training | Pending; legacy RF is historical only |
| RF + IF, XGBoost + IF, RF + AE | Pending |
| Validation-only threshold optimization | Pending |
| Unseen attack performance evaluation | Protocol and data ready; models/evaluation pending |
| Comparative analysis and final model selection | Pending |
| Offline CSV Streamlit dashboard | Sample ready; implementation pending |

No detector model was trained, no new detector performance was measured, and no
dashboard was implemented in Phase 2. Stop here until the next phase is requested.
Future commits use the requested email `deepshikhrani297@gmail.com` in this repository.

## Reproduction

```powershell
.\.venv\Scripts\python.exe -m scripts.prepare_dataset --sample-size 200000 --category-floor 1000
.\.venv\Scripts\python.exe -m scripts.verify_dataset --check-raw
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

See `results/dataset/preprocessing_summary.md`, `dataset_manifest.json`,
`unseen_attack_protocol.json` and `phase2_verification.json` for detailed evidence.

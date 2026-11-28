# NetSentinels project progress

Updated: 29 November 2026 (Asia/Kolkata). Deadline: 29 November 2026, afternoon.

## Phase 1: completed and pushed

The existing repository was fetched into the supplied empty workspace, then reorganized
without losing user changes, datasets, historical metrics, models or academic artifacts.
Cleanup was committed and pushed as `bf54f02` on `codex/phase-1-cleanup` after authorization.
See `CLEANUP_SUMMARY.md` and the preserved Phase 1 evidence in `results/dataset/`.

## Phase 2: completed and pushed (`7088c64`)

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

Python 3.12.10 and all pinned dependencies import successfully, including XGBoost.
The former native-library restriction did not reproduce in Phase 3; no security
settings were changed. See `results/comparison/environment_phase3.json`.
Use `.venv/Scripts/python.exe`; the global Windows alias is broken.

## Phase 3: completed

Four real fits completed sequentially: RF, IF, XGBoost, Autoencoder. Each experiment
saved its outputs and updated this progress record immediately. Verification recomputed
all reported metrics and validation thresholds from saved predictions, checked identical
test IDs and artifact hashes, independently scored saved models, and checked 300-DPI images.
Seven unit tests and dependency consistency checks passed. No preprocessing was refitted.
XGBoost leads the supervised group by observed test F1; Autoencoder leads the anomaly
group. The latter still misses 45.48% of attacks at its validation-selected threshold.
No final overall model selection or held-out evaluation was performed in Phase 3.
Full results and timing definitions: `results/comparison/individual_model_comparison.md`.

## Remaining work

The user authorized Phase 4 after the Phase 3 commit and push: three hybrids, separate
held-out-category fits, seven-model comparison and validation-based final recommendation.
Dashboard implementation remains outside Phase 4. Screenshots will be collected by the
user after Phase 6; logs, numerical evidence and original figures are retained now.

## Reproduction

```powershell
.\.venv\Scripts\python.exe -m scripts.prepare_dataset --sample-size 200000 --category-floor 1000
.\.venv\Scripts\python.exe -m scripts.verify_dataset --check-raw
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

See `results/dataset/preprocessing_summary.md`, `dataset_manifest.json`,
`unseen_attack_protocol.json` and `phase2_verification.json` for detailed evidence.

<!-- PHASE3_RESULTS_START -->
## Phase 3 individual experiments

Each row is updated only after that model's artifacts and figures are saved. No hybrid or dashboard work is included.

| Model | Status | Test F1 | Test FPR | Validation-selected threshold | Fit seconds |
| --- | --- | ---: | ---: | ---: | ---: |
| Random Forest | Completed | 99.59% | 0.17% | 0.35 | 6.50 |
| Isolation Forest | Completed | 58.07% | 6.38% | 0.475617 | 0.49 |
| XGBoost | Completed | 99.62% | 0.13% | 0.7 | 5.84 |
| Autoencoder | Completed | 62.42% | 5.34% | 0.059163439 | 20.13 |

Results: `results/individual/<model>/`. Models and full per-record predictions remain local; compact metrics, curve data, figures and provenance are tracked.
The standard 40,003 test record IDs are identical across models. IF/AE fit only benign training rows; validation labels calibrate their anomaly thresholds.
<!-- PHASE3_RESULTS_END -->

# NetSentinels project progress

## Post-project cleanup — 30 November 2026

With explicit user approval, removed the obsolete dashboard, old environment lock,
legacy Random Forest trainer/loader, and both screenshot guides. The report, paper
and screenshot collection are complete. Removed files remain recoverable through
Git history; see `archive/README.md`. Current code, datasets, fitted models,
experimental evidence, academic documents and actual screenshots are preserved.
The earlier cleanup also removed seven Python cache directories and 14 temporary
figure-review collages, retaining the original figures and logs.

The historical phase descriptions below record the state at that time; their old
file mappings and screenshot-guide requirements are not current instructions.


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

## Phase 3: completed and pushed (`946e692`)

Four real fits completed sequentially: RF, IF, XGBoost, Autoencoder. Each experiment
saved its outputs and updated this progress record immediately. Verification recomputed
all reported metrics and validation thresholds from saved predictions, checked identical
test IDs and artifact hashes, independently scored saved models, and checked 300-DPI images.
Seven unit tests and dependency consistency checks passed. No preprocessing was refitted.
XGBoost leads the supervised group by observed test F1; Autoencoder leads the anomaly
group. The latter still misses 45.48% of attacks at its validation-selected threshold.
No final overall model selection or held-out evaluation was performed in Phase 3.
Full results and timing definitions: `results/comparison/individual_model_comparison.md`.

## Phase 4: completed

Three standard hybrids reuse Phase 3 models. Four new held-out-category individual
fits and three held-out hybrids also completed. All 30 OR/AND/weighted configurations
are preserved across the two experiments. Fresh held-out preprocessing fits only
113,682 training rows; DDoS is absent from training and validation. All seven models
share the 48,427 held-out-experiment test records, including 10,530 DDoS flows.

Validation selected weighted fusion (0.75 supervised / 0.25 anomaly) for all hybrids.
XGBoost + Isolation Forest is recommended for the future dashboard by standard
validation F1. Its advantage over XGBoost is very small, with higher inference cost.
Random Forest has the highest observed held-out DDoS recall; that separate test
finding did not change the standard recommendation. Full numerical findings and
limitations: `results/comparison/phase4/phase4_summary.md`.

All individual artifacts and 30 fusion configurations passed recomputation checks.
Nine unit tests passed. The 79 Phase 4 figures were checked for 300-DPI metadata and
visually reviewed; a crowded comparison legend was corrected without changing data.
Training, prediction, threshold and configuration evidence remains saved separately.
No experiments are incomplete. No dashboard was implemented in Phase 4.

## Remaining work

Stop after Phase 5. Final integration/report work awaits Phase 6
instructions. The user will collect screenshots after Phase 6; no intermediate
screenshots are requested. The accumulating guide supplies exact saved logs, paths,
original figures, captions, expected output, chapter and essential/optional status.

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

<!-- PHASE4_RESULTS_START -->
## Phase 4 persisted experiments

Rows appear after outputs are saved; standard Phase 3 evidence is preserved separately.

| Experiment | Model | Status | Test F1 | Test FPR |
| --- | --- | --- | ---: | ---: |
| standard | Random Forest + Autoencoder | Completed | 99.61% | 0.136% |
| standard | Random Forest + Isolation Forest | Completed | 99.58% | 0.133% |
| standard | XGBoost + Isolation Forest | Completed | 99.64% | 0.123% |
| unseen_attack | Autoencoder | Completed | 69.36% | 2.497% |
| unseen_attack | Isolation Forest | Completed | 61.98% | 4.915% |
| unseen_attack | Random Forest | Completed | 86.92% | 0.168% |
| unseen_attack | XGBoost | Completed | 85.96% | 0.107% |
| unseen_attack | Random Forest + Autoencoder | Completed | 86.90% | 0.126% |
| unseen_attack | Random Forest + Isolation Forest | Completed | 86.89% | 0.120% |
| unseen_attack | XGBoost + Isolation Forest | Completed | 86.65% | 0.120% |

Full configuration and prediction evidence is in each experiment directory. Only validation selects operating settings.
<!-- PHASE4_RESULTS_END -->

## Phase 5: offline dashboard completed

Implemented the five requested Streamlit pages with the restrained light/navy theme.
The dashboard reuses the standard fitted preprocessing, four individual models and
three frozen hybrids. XGBoost + Isolation Forest is the default. It never trains on
startup, fits upload statistics, infers named attack categories or persists uploads.
CSV validation, optional ground-truth evaluation, score interpretation, row/size
limits, suspicious-record filters and all/filtered CSV downloads are implemented.

Launch: `.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py --server.port 8501`.
Entry: `dashboard/app.py`. Sample: `data/samples/dashboard_sample.csv`.

Verification: 20 project tests passed, including all seven score/prediction parity
checks against saved Phase 3/4 evidence, all five pages, valid/invalid file-uploader
inputs, labeled/unlabeled analysis, filters, downloads and missing artifacts.
The server was actually launched locally. Browser layout checks used 1366×768 and
1920×1080. The real browser sample run and CSV download produced 200 rows, 132 benign
and 68 malicious. Browser file-picker automation failed; upload behavior was tested
through Streamlit AppTest and manual instructions are supplied. No browser-upload
success is claimed.

Immutable verification logs, compact sample predictions for each model, frozen
configuration references, hashes and ten 300-DPI original chart exports are in
`results/dashboard/phase5/`; `LATEST.json` identifies the successful current run.
Graphs regenerate from saved numerical results without inference or retraining.
Earlier experimental evidence is unchanged. The screenshot guide includes all 11
requested dashboard views; collection remains deferred until Phase 6.

Publishing policy: only `codex/phase-1-cleanup`, commit email
`deepshikhrani297@gmail.com`. At the initial check Phase 4 had not reached remote
`main`, so no revert or history rewrite was necessary. A later fetch observed the
external PR #4 merge into main (`8775eac`); that existing merge is preserved.
Phase 5 is pushed only to the requested branch for the user's manual integration.
Phase 5 was committed and its remote push verified as
`eb5b63e03873b6025d34102c8f763eeac7be059b` on `codex/phase-1-cleanup`.

## Phase 6: final implementation and evidence completed

The dashboard refinement requested before Phase 6 improved typography, spacing,
navigation, metric panels and chart labels while preserving its five-page scope.
Phase 5's committed implementation and experimental results are preserved.

The final audit completed successfully on 29 November 2026. It checked all raw hashes,
train-only preprocessing statistics, split counts and zero exact-feature overlap;
independently rescored every individual test record in both protocols; recomputed
metrics/thresholds and all 30 hybrid configurations; confirmed held-out DDoS exclusion
and validation-only final selection. All 21 tests passed, including displayed metrics
against saved sources and dashboard/direct-inference sample parity. No detector was
retrained and no experimental metric was edited. The actual default sample produces
132 benign and 68 malicious predictions among 200 records.

Immutable audit evidence: [final run](results/final/20261129T095037080664Z/verification.json)
and its separate dataset, standard/held-out model, hybrid and functional-test logs.
Previous Phase 2–5 verification outputs remain untouched. Browser file-picker automation
remains an honestly recorded limitation; valid/invalid uploads passed through AppTest.

Research outputs include 14 CSV/Markdown table pairs, 30 original 300-DPI PNGs including
three implemented-system diagrams, three diagram SVGs, and source hashes. Regeneration
checks compare the saved tables/PNGs without fitting. The final screenshot guide provides
24 sequential entries (15 essential and nine optional), exact commands/pages, expected
output, filenames, captions and chapters. Original graphs/diagrams are inserted directly.
The earlier screenshot instructions are archived. No user screenshots were required.

[FINAL_RESULTS.md](FINAL_RESULTS.md), [RESEARCH_FINDINGS.md](RESEARCH_FINDINGS.md),
[README.md](README.md), [EXPERIMENT_INDEX.md](EXPERIMENT_INDEX.md) and the
[asset index](report_assets/README.md) provide final results, limitations, direct evidence
links and commands to redisplay/regenerate results without expensive training.

All requested standard/held-out experiments and feasible Phase 6 checks are complete.
The final selected detector remains XGBoost + Isolation Forest; Random Forest has the
highest observed held-out DDoS recall. Small hybrid gains do not establish statistical
significance or real-world zero-day detection. Large arrays, per-record predictions and
detectors remain local and Git-ignored; keep this workspace for report collection.

Publishing target remains `codex/phase-1-cleanup` for manual integration into main.
The final fetch observed the user's Phase 5 merge (PR #5, remote main `8343b88`).
Its tracked tree matched the Phase 5 branch exactly; the working branch fast-forwarded
to that merge without changing or discarding Phase 6 work. Phase 6 is published only
to the requested branch, leaving its main integration to the user.
The Phase 6 commit hash is supplied in the completion message and Git history, avoiding
a self-referential hash in this file. No automatic next phase or additional scope follows.

## Dataset storage follow-up

At the user's request after Phase 6, the eight original CICIDS2017 source CSVs were
copied into `data/raw/`, and the four already generated Phase 2 processed files in
`data/processed/phase2/` were added for repository storage. All 12 files matched the
sizes and SHA-256 hashes in `results/dataset/dataset_manifest.json`. They are tracked
through Git LFS because multiple files exceed GitHub's ordinary Git file limit.
The original external source files and prior experimental evidence remain intact.

## Dashboard visual follow-up

The five Streamlit pages gained a consistent sidebar brand, selected navigation state,
page introductions and clearer metric panels. The changes are presentation-only.
All 12 dashboard tests passed, including saved prediction parity, upload validation
and all-page rendering. The overview, traffic form and model comparison were visually
checked in the local browser; the narrower desktop layout showed no document overflow.

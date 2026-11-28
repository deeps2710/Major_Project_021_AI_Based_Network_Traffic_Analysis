# NetSentinels project progress

Updated: 28 November 2026 (Asia/Kolkata). Deadline: 29 November 2026, afternoon.

## Phase 1: completed

- Inspected all 13 files in upstream commit `bad77971d75ec770412a40e8b4c01cbe678e321c`, including scripts, dependencies, model metadata, metrics, dataset documentation, academic PDF and presentation. The MP4 was inventoried and preserved as an academic artifact; its contents were not transcribed.
- The supplied workspace initially contained only an empty `.git`, no commits, no remote, and no uncommitted user files. Fetched the existing repository into this same directory and created local branch `codex/phase-1-cleanup` from `origin/main`.
- Preserved the original Git history. No reset, clean, commit, push, or remote write was performed.
- Separated reusable preprocessing and Random Forest training code; centralized portable paths and an external raw-data override.
- Archived the old dashboard and dependency lock. Preserved all academic artifacts, the useful saved model, and historical metrics.
- Located eight raw CICIDS2017 CSVs externally; recorded sizes, headers, five-row previews, and SHA-256 hashes. Did not copy, modify, or perform EDA on the datasets.
- Installed dependencies in an isolated Python 3.12 environment and pinned requirements. Added read-only verification commands; native import verification exposed a Windows policy blocker.
- Added cleanup audit, dataset inventory, experiment register, and screenshot guide. No screenshots were fabricated.

## Required work in subsequent phases

| Work | Status | Acceptance requirement |
| --- | --- | --- |
| Dataset preparation and EDA | Pending | Preserve attack categories, provenance, distributions and split manifests |
| Leakage-safe preprocessing | Pending | Fit feature selection, imputation and scaling on training data only |
| Random Forest | Historical implementation available | Re-run under the shared experimental protocol |
| XGBoost | Installed; native import blocked; implementation pending | Same features, splits and evaluation protocol |
| Isolation Forest | scikit-learn import verified; implementation pending | Define normal-only fitting and anomaly-score direction |
| Autoencoder | CPU implementation planned; pending | Bottleneck reconstruction, normal-only fitting, train-only scaling |
| RF + IF; XGBoost + IF; RF + AE | Pending | Fit score normalization and fusion parameters using training/validation only |
| Threshold optimization | Pending | Tune on validation, never on final test labels |
| Unseen attack evaluation | Pending | Exclude chosen attack categories from training and threshold tuning |
| Comparative analysis and final selection | Pending | Precision, recall, F1, FPR, ROC/PR-AUC, time and memory on common splits |
| Offline CSV Streamlit dashboard | Pending | Load selected model/schema; no live traffic capture |

No other individual or hybrid models are in the revised scope.

## Reuse caveats discovered during inspection

The retained preprocessing is intentionally still a legacy baseline. It samples up to
20,000 rows per file, taking up to 2,000 per 100,000-row chunk with seed 42. This is
not uniform reservoir sampling and may miss rare/later attacks. It drops all-empty
and constant columns before splitting, and returns binary labels without original
attack categories or source-file provenance. These need revision before comparable
or unseen-category experiments. Its label rule treats every non-BENIGN label as an attack.

The historical script performs an 80/20 stratified random split, fits median imputation
inside a Random Forest pipeline, and records 70 features. Deduplication includes the
binary target, so feature-identical rows with conflicting labels can remain. It is not
a time/group-disjoint evaluation. There is no separate validation split, threshold
tuning, unseen-attack result, dataset hash manifest, or measured timing for that run.

The raw headers repeat `Fwd Header Length`; pandas historically mangles the second
name to `Fwd Header Length.1`. A future shared schema must resolve this consistently.
The inspector's five-row labels are availability previews, not full class coverage.

The archived dashboard has useful upload, feature-alignment and CSV export ideas,
but permits absent features to be imputed and embeds an older single-model narrative.
It is not an active entry point and has not been rewritten during Phase 1.

## Environment and blockers

Python 3.12.10 is installed. Its base environment initially contained only pip 25.0.1.
The usable interpreter was found beneath `%LOCALAPPDATA%\Python\pythoncore-3.12-64`;
the WindowsApps `python` alias did not execute. Use the repository `.venv` directly.
Core versions from the historical lock were retained where applicable; XGBoost and
Matplotlib were added. Plotly is absent from active direct requirements because its
only consumer is archived. No TensorFlow/PyTorch or CUDA setup is needed for the
planned lightweight Autoencoder. GPU functionality was not tested.

Repository cleanup is complete. Environment readiness remains blocked: Windows
Application Control rejected native pandas and XGBoost libraries even during approved
execution outside the restricted sandbox. `pip check` passes, while the import verifier
returns `ready: false` and exit code 1. scikit-learn imported in the approved check,
but its first sandboxed import also encountered a policy restriction. No Windows
security setting was changed. Resolve library approval through the machine's normal
application policy or use an approved environment, then rerun the README checks.
Full error messages are in `results/dataset/environment.json`.

Later experiments also depend on completing the preprocessing and evaluation protocol
above. The raw data lives outside Git, so another machine
must supply its own data path. The old model is historical evidence, not a selected
final model. Loading the saved estimator and importing the pandas-dependent baseline
were not verified because of the native-library restriction; artifact hashes and
source syntax/structure were checked instead. All remaining research and dashboard
work is intentionally outside Phase 1.

## Verification

Commands and recorded outcomes are in `CLEANUP_SUMMARY.md`. Compact evidence is in
`results/dataset/availability.json`, `results/dataset/environment.json`, and
`results/dataset/cleanup_manifest.json`; transient logs remain ignored under `logs/`.

# Phase 1 repository cleanup summary

## Post-project cleanup — 30 November 2026

With explicit user approval, removed the obsolete dashboard, old environment lock,
legacy Random Forest trainer/loader, and both screenshot guides. The report, paper
and screenshot collection are complete. Removed files remain recoverable through
Git history; see `archive/README.md`. Current code, datasets, fitted models,
experimental evidence, academic documents and actual screenshots are preserved.
The earlier cleanup also removed seven Python cache directories and 14 temporary
figure-review collages, retaining the original figures and logs.

Verification: all 21 project tests passed. All 14 CSV/Markdown tables and 30 PNGs
matched a regenerated asset package; 344 current documentation links resolved.
Logs are in `results/final/cleanup_20261130/`. No experiment was retrained.

The historical phase descriptions below record the state at that time; their old
file mappings and screenshot-guide requirements are not current instructions.


Completed: 28 November 2026 (Asia/Kolkata). Scope ends at preparation; no model fitting,
new evaluation experiments or dashboard implementation was performed.

## Baseline and preservation

The provided directory initially contained an empty Git repository: no commits,
working files, remote, or uncommitted user edits. The existing GitHub repository
`deeps2710/Major_Project_021_AI_Based_Network_Traffic_Analysis` was fetched into that
directory; no separate repository was created. Cleanup is on local branch
`codex/phase-1-cleanup` based on `bad77971d75ec770412a40e8b4c01cbe678e321c`.
No commits or remote pushes were made. Git history remains intact.

All 13 original tracked files were inventoried before editing, including byte counts
and SHA-256 values. `results/dataset/cleanup_manifest.json` maps every original file
to its outcome and verifies byte identity for preserved artifacts. Moves appear as
deletions plus untracked destination files until the changes are staged; this is
normal for an unstaged Git working tree. The user has not been asked to stage or push.

## File-by-file decisions

| Original | Outcome | Reason |
| --- | --- | --- |
| `train_model.py` | Split into `src/preprocessing/cicids2017.py` and `src/models/random_forest.py` | Retain reusable sampling, cleaning, imputation, RF and metrics logic; centralize paths |
| `inspect_data.py` | Reworked as `scripts/inspect_data.py` | Bounded-memory availability check, optional hashes, configurable raw path, JSON evidence |
| `app.py` | Moved unchanged to `archive/legacy_dashboard/app.py` | Superseded single-model dashboard; preserve reusable UI ideas outside active implementation |
| `models/traffic_model.joblib` | Moved unchanged to `models/legacy/traffic_model.joblib` | Useful trained model and historical evidence; protect from future overwrites |
| `reports/metrics.json` | Moved unchanged to `results/individual/legacy_random_forest/metrics.json` | Preserve original scores separately from future experiments |
| `requirements-lock.txt` | Moved unchanged to `archive/legacy_environment/requirements-lock.txt`; new root lock generated | Preserve original environment; record installed dependency resolution |
| `requirements.txt` | Updated | Retain compatible core versions; add XGBoost/Matplotlib; remove direct Plotly dependency |
| `.gitignore` | Updated | Ignore environments, caches, credentials, nested datasets, new model binaries and transient output |
| `data/README.md` | Updated | External dataset configuration and corrected commands |
| `src/.gitkeep` | Removed | Redundant now that real source files exist; original empty blob remains in Git history |
| `AI-Based_Network_Traffic_Analysis_phase-1_Major_Project_Report.pdf` | Moved unchanged to `report_assets/archive/` | Preserve 22-page scanned academic report |
| `PPT_AI_Based_Network_Traffic_Analysis_Phase_I_Updated_Unsupervised.pptx` | Moved unchanged to `report_assets/archive/` | Preserve seven-slide historical presentation |
| `Major Project Phase-1 Report.mp4` | Moved unchanged to `report_assets/archive/` | Preserve academic video; inventoried, not transcribed |

The old training, inspection and configuration versions remain recoverable through
Git history. No original dataset, useful trained model, academic report or result
was deleted. Empty future output folders use directory markers only, not pretend
implementation scripts. The empty old `reports/` directory and temporary PDF review
images were removed after inspection.

## Active implementation and reusable components

The retained Random Forest baseline now imports legacy preprocessing from `src/`.
Paths are based on the source file's repository location, with raw data configurable
through CLI, environment or ignored local JSON. Future baseline outputs use
`models/random_forest/` and `results/individual/random_forest/`, leaving historical
artifacts untouched. Original training settings and scientific behavior are retained;
the limitations needing later changes are documented in `PROJECT_PROGRESS.md`.

Reusable elements include chunked CSV reading, column normalization, numeric coercion,
infinity handling, identifier exclusion, pipeline-based imputation, Random Forest
training, metric serialization, and the saved feature schema. The CSV inspector and
environment checker are usable now. XGBoost, Isolation Forest, Autoencoder, hybrids,
new evaluation and the final dashboard are not implemented in this phase.

No K-Means, MiniBatch K-Means, LOF, browser extension, live monitoring or XAI implementation
exists in this checkout. Such algorithms/proposals appear in historical academic
material, which was preserved. The separate neighboring IF-LOF project was not modified.

## Datasets and environment

Eight CSVs are available externally, totaling 884,645,759 bytes. All have 79 header
columns including `Label`; full hashes and five-row availability previews are recorded.
No new data copies were made. See `DATASET_INVENTORY.md` for scope and limitations.

An isolated `.venv` uses Python 3.12.10. Core direct dependencies retain the historical
versions: NumPy 2.4.6, pandas 3.1.0, scikit-learn 1.9.1, joblib 1.6.0 and Streamlit 1.66.1.
XGBoost 3.4.1 and Matplotlib 3.11.2 were added. Transitive dependencies were resolved
and frozen into the new root `requirements-lock.txt`. CPU Autoencoder work will reuse
scikit-learn's `MLPRegressor`; no separate deep-learning framework was installed.
GPU execution was not tested. The useful historical model is a deliberate exception
to the ignore rule for newly generated model binaries.

## Verification commands

Run from the repository root; these commands do not train models:

```powershell
.\.venv\Scripts\python.exe -m scripts.verify_environment
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m scripts.inspect_data
git diff --check
git status --short
```

Additional verification covers preserved-file hashes, Python syntax and preserved
training/preprocessing AST structure, configured path resolution independent of working
directory, metrics arithmetic, and ignore rules for nested datasets,
credentials, virtual environments and new model binaries. Recorded final outcomes are
in `results/dataset/phase1_verification.json`.

## Deliverables and remaining work

The updated README, progress tracker, experiment index, this summary, dataset inventory
and `report_assets/SCREENSHOT_GUIDE.md` complete Phase 1. No fabricated screenshots or
experimental results were added. Repository cleanup checks pass, but environment
readiness is blocked by Windows Application Control rejecting native pandas and
XGBoost libraries, including outside the restricted sandbox. Package installation
and `pip check` succeeded; `scripts.verify_environment` returns exit code 1 with
`ready: false`. Full errors are in `results/dataset/environment.json`. The saved model
was preserved and inspected for embedded version metadata, but loading it and importing
the pandas-dependent baseline were not verified. No security settings were changed.

Resolve native-library approval through the machine's normal application policy or
use an approved Python environment, then rerun the verification commands above.
Future research must also address split leakage, category preservation, sampling and
validation-based tuning.
Use `.venv\Scripts\python.exe` because the global `python` app alias does not execute
on this machine. Raw data configuration is local and must be supplied on another machine.

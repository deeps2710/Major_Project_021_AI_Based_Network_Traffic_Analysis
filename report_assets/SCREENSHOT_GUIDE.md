# NetSentinels evidence and screenshot guide

Collect screenshots after Phase 6. No intermediate screenshot action is required.
The sections for earlier phases describe their historical state. For graphs and confusion
matrices, use the original 300-DPI PNG files listed here directly in the report.
Saved logs redisplay actual output without training. All commands use the repository root.

Capture real output with Windows Snipping Tool (`Win+Shift+S`) and save PNGs into
`report_assets/screenshots/`. No screenshots have been generated for you. Run the
commands below in PowerShell from the NetSentinels repository root. Maximize the
terminal, use a readable font, and include the command and its output. Avoid exposing
unrelated windows or secrets; redact your username if needed and disclose the redaction.

## 1. Cleaned repository structure

```powershell
Get-ChildItem -Force | Where-Object { $_.Name -notin @('.git', '.venv') } | Select-Object Mode, Name
tree src /A /F
tree report_assets /A
```

Use a second capture if needed. Do not run an unfiltered recursive tree over `.venv`.
Suggested filenames: `phase1_01_repository_root.png`, `phase1_01b_source_structure.png`.
Caption: **NetSentinels repository after Phase 1 restructuring, with reusable source,
historical artifacts, research results and future dashboard work separated.**

## 2. Available raw dataset files

```powershell
.\.venv\Scripts\python.exe -m scripts.inspect_data
$rawData = .\.venv\Scripts\python.exe -c "from src.paths import raw_data_dir; print(raw_data_dir())"
Get-ChildItem -LiteralPath $rawData -File -Filter '*.csv' | Select-Object Name, Length
```

The configured source is also shown in local `config/local.json`; the portable
inventory is `results/dataset/availability.json`. `data/raw/` is intentionally empty
because the existing files are referenced externally.
Suggested filename: `phase1_02_raw_dataset_availability.png`.
Caption: **Eight locally available CICIDS2017 CSV files (884,645,759 bytes total),
referenced in place without duplicating raw data into the repository.**

## 3. Python environment and dependency verification

```powershell
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -m scripts.verify_environment
.\.venv\Scripts\python.exe -m pip check
```

Suggested filename: `phase1_03_environment_verification.png`.
Current caption: **Isolated Python 3.12 environment with installed dependencies and
successful dependency consistency check; import verification identifies Windows
Application Control restrictions on native libraries. No training performed.**

After the policy restriction is resolved and every import passes, capture fresh output
and use: **Isolated Python 3.12 environment with verified NumPy, pandas, scikit-learn,
XGBoost, Matplotlib, Streamlit and joblib imports; no training performed.**
Do not use the success caption while the verifier reports `ready: false`.

These screenshots document preparation only. Do not label them as model accuracy,
training completion, GPU acceleration, a working final dashboard, or unseen-attack results.

## Phase 2 screenshots

Run from the repository root after `scripts.prepare_dataset` and `scripts.verify_dataset`
complete. The figures below are computed from real data; capture their display yourself.
Keep the original 300-DPI PNGs for the report rather than substituting screenshots when
high-resolution figures are required. No detector model has been trained.

### 1. Raw dataset preview

```powershell
.\.venv\Scripts\python.exe -c "import pandas as pd; from src.paths import raw_data_dir; p=next(raw_data_dir().rglob('Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv')); d=pd.read_csv(p,nrows=5); d.columns=d.columns.str.strip(); print(p.name); print(d[['Destination Port','Flow Duration','Total Fwd Packets','Label']].to_string(index=False))"
```

Filename: `phase2_01_raw_preview.png`.
Caption: **Raw CICIDS2017 PortScan-file preview, showing flow measurements and original labels before preprocessing.**

### 2. Full dataset inspection output

```powershell
.\.venv\Scripts\python.exe -c "import json; d=json.load(open('results/dataset/dataset_summary.json')); print({k:d[k] for k in ['original_records','original_benign_records','original_malicious_records','original_feature_count','missing_values','invalid_nonnumeric_values','positive_infinity_values','negative_infinity_values','eligible_unique_records','sampled_records']})"
.\.venv\Scripts\python.exe -m scripts.verify_dataset
```

Filename: `phase2_02_dataset_inspection.png`.
Caption: **Full-file dataset counts and verification of persisted Phase 2 data, schemas and preprocessing.**

### 3. Cleaning summary

```powershell
Import-Csv results/dataset/data_cleaning_summary.csv | Format-Table scope, step, records_before, records_removed, records_after -AutoSize
```

Filename: `phase2_03_cleaning_summary.png`.
Caption: **Record accounting for invalid labels, conflicting groups, redundant records, sampling and post-transformation duplicate exclusion.**

### 4. Benign versus malicious distribution

Open `results/dataset/figures/01_benign_vs_malicious.png`.
Numerical source: `results/dataset/eda_binary_distribution.csv`.
Filename: `phase2_04_benign_malicious.png`.
Caption: **Observed benign and malicious traffic counts in the original data and category-aware sample.**

### 5. Individual attack category distribution

Open `results/dataset/figures/02_attack_categories.png`.
Numerical source: `results/dataset/eda_category_distribution.csv`.
Filename: `phase2_05_attack_categories.png`.
Caption: **Actual CICIDS2017 category coverage before and after sampling; the logarithmic count axis keeps minority categories visible.**

### 6. Feature correlation heatmap

Open `results/dataset/figures/04_feature_correlation.png`.
Numerical source: `results/dataset/eda_correlation.csv`.
Filename: `phase2_06_correlation_heatmap.png`.
Caption: **Pearson correlations for a manageable, predefined subset of imputed standard-training features; validation and test data are excluded.**

### 7. Dataset split summary

```powershell
Import-Csv results/dataset/split_summary.csv | Group-Object experiment, split | ForEach-Object { [pscustomobject]@{ExperimentAndSplit=$_.Name; Records=($_.Group | Measure-Object records -Sum).Sum} } | Format-Table -AutoSize
```

Also open `results/dataset/figures/05_split_distributions.png`.
Filename: `phase2_07_split_summary.png`.
Caption: **Separate standard and held-out-category train, validation and test partitions, with identical feature records excluded across splits.**

### 8. Held-out attack selection

```powershell
$protocol = Get-Content results/dataset/unseen_attack_protocol.json -Raw | ConvertFrom-Json
$protocol | Select-Object held_out_category, selection_rule, sampled_held_out_records, held_out_records_in_final_test, held_out_test_records_excluded_by_duplicate_policy | Format-List
```

Filename: `phase2_08_held_out_selection.png`.
Caption: **Held-out attack category selected from availability before preprocessing fitting or model analysis, with its records excluded from unseen training and validation.**

Additional report figures: `03_missing_invalid_values.png` and
`06_preprocessing_record_counts.png` in the same figures directory. Their corresponding
`eda_quality_summary.csv` and `eda_record_counts.csv` contain all plotted values.

## Phase 3 evidence (collect after Phase 6)

Every item below is **essential**; recommended chapter: **Experimental Results and
Analysis**, except item 7, whose architecture also belongs in **Methodology**.
The title, expected output and caption are supplied separately for reproducible collection.
Images are original exports; their suggested filenames are report-copy names.

| No. / title | Exact command or original file | Expected visible output | Suggested filename | Suggested caption |
| --- | --- | --- | --- | --- |
| P3-01 RF training/evaluation | `Get-Content results/individual/random_forest/training_log.txt` | Actual START, frozen threshold 0.35, COMPLETE, test F1 99.5886%, timings and output path | `phase3_01_rf_completion.png` | Random Forest execution and validation-selected operating threshold on the standard split. |
| P3-02 RF confusion matrix | `results/individual/random_forest/confusion_matrix.png` | BENIGN/ATTACK test counts; rows actual, columns predicted | `phase3_02_rf_confusion_matrix.png` | Random Forest confusion matrix on the common 40,003-record test set. |
| P3-03 XGBoost training/evaluation | `Get-Content results/individual/xgboost/training_log.txt` | Actual threshold 0.7, test F1 99.6239%, timings and output path | `phase3_03_xgboost_completion.png` | XGBoost execution using CPU histogram training and validation threshold calibration. |
| P3-04 XGBoost confusion matrix | `results/individual/xgboost/confusion_matrix.png` | Actual benign and malicious test counts | `phase3_04_xgboost_confusion_matrix.png` | XGBoost confusion matrix at its frozen validation-selected threshold. |
| P3-05 IF training/evaluation | `Get-Content results/individual/isolation_forest/training_log.txt` | 94,909 benign fit records, actual completion and test F1 58.0742% | `phase3_05_if_completion.png` | Isolation Forest fitted on benign records and calibrated using labeled validation traffic. |
| P3-06 IF anomaly distribution | `results/individual/isolation_forest/anomaly_score_distribution.png` | Benign/malicious score distributions with the selected threshold | `phase3_06_if_scores.png` | Continuous Isolation Forest threat scores on the standard test set. |
| P3-07 AE architecture/completion | `Get-Content results/individual/autoencoder/architecture.json; Get-Content results/individual/autoencoder/training_log.txt` | 69-64-32-16-32-64-69 network, 20 actual epochs, best epoch 19, threshold and completion | `phase3_07_ae_completion.png` | CPU Autoencoder architecture and independently validated training completion. |
| P3-08 AE loss curve | `results/individual/autoencoder/training_validation_loss.png` | Per-epoch training and independent benign-validation MSE; best epoch marked | `phase3_08_ae_loss.png` | Reconstruction MSE during 20 epochs, with epoch 19 restored by benign-validation loss. |
| P3-09 AE error distribution | `results/individual/autoencoder/reconstruction_error_distribution.png` | Benign/malicious log-scale MSE distributions and selected threshold | `phase3_09_ae_errors.png` | Test reconstruction errors at the validation-calibrated anomaly threshold. |
| P3-10 Consolidated comparison | `Get-Content results/comparison/individual_model_comparison.md` | Four actual models, precision/recall/F1/AP/FPR, timings, limitations | `phase3_10_individual_comparison.png` | Individual detector comparison on identical standard test records; no final system selected in Phase 3. |

Optional original report images: each model's `roc_curve.png`,
`precision_recall_curve.png`, `performance_metrics.png`, `threshold_analysis.png`, and
Autoencoder `reconstruction_error_threshold.png`. Recommended chapter: Experimental
Results and Analysis. Captions should name the model, standard split and plotted metric.
Combined originals are in `results/comparison/`: `individual_model_performance.png`,
`combined_roc_curves.png`, `combined_precision_recall_curves.png`,
`false_positive_rate_comparison.png`, `training_inference_time_comparison.png`.
Average precision (AP) is not trapezoidal PR-AUC.

Redisplay saved summaries without fitting:

```powershell
Get-Content results/individual/autoencoder/experiment_summary.md
Import-Csv results/comparison/individual_model_comparison.csv | Format-Table model_display_name, precision, recall, f1_score, false_positive_rate -AutoSize
Get-Content results/comparison/phase3_verification.json
```

Regenerate all original figures from compact saved numerical outputs, without models,
raw datasets or retraining:

```powershell
.\.venv\Scripts\python.exe -m scripts.train_individual --model all --regenerate-figures
.\.venv\Scripts\python.exe -m scripts.compare_individual
```

Actual validation/test prediction CSVs and fitted model files remain in their local
experiment directories and `models/individual/<model>/`. They are Git-ignored; retain
this workspace through report collection. `completion.json` records their hashes.
Compact curve/histogram tables, metrics, configuration, logs, histories and figures
are committed. Never label these standard results as held-out or real-world zero-day detection.

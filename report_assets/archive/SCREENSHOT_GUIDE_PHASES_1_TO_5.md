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

## Phase 4 evidence (collect after Phase 6)

No screenshot collection is needed now. Every row is **essential**. Recommended chapter:
**Experimental Results and Analysis**, with final model selection also used in
**Conclusion and Future Work**. Original figures should be inserted directly into the report.
`RF`, `XGB`, `IF` and `AE` mean Random Forest, XGBoost, Isolation Forest and Autoencoder.

| No. / title | Exact command or original file | Expected visible output | Suggested filename | Suggested figure caption |
| --- | --- | --- | --- | --- |
| P4-01 Original RF + IF hybrid | `Get-Content results/hybrid/rf_if/evaluation_log.txt; Get-Content results/hybrid/rf_if/experiment_summary.md` | Frozen weighted_075 configuration, actual completion, test F1 99.5820%, full combined timing | `phase4_01_rf_if_evaluation.png` | Original proposed Random Forest–Isolation Forest hybrid evaluated on the standard split. |
| P4-02 XGB + IF hybrid | `Get-Content results/hybrid/xgb_if/evaluation_log.txt; Get-Content results/hybrid/xgb_if/experiment_summary.md` | Actual weighted_075 completion, test F1 99.6358%, inference about 0.212 s | `phase4_02_xgb_if_evaluation.png` | XGBoost–Isolation Forest hybrid using independently validation-selected score fusion. |
| P4-03 RF + AE hybrid | `Get-Content results/hybrid/rf_ae/evaluation_log.txt; Get-Content results/hybrid/rf_ae/experiment_summary.md` | Actual completion, frozen configuration, metrics and cost | `phase4_03_rf_ae_evaluation.png` | Random Forest–Autoencoder hybrid evaluated without refitting its standard components. |
| P4-04 All fusion strategies | `Import-Csv results/comparison/phase4/fusion_strategy_comparison.csv | Format-Table experiment, model, configuration_id, f1_score_validation, f1_score_test, false_positive_rate_test -AutoSize` | 30 configuration results across two experiments, including poor OR/AND cases | `phase4_04_fusion_strategies.png` | OR, AND and three weighted-fusion settings, with all unfavorable outcomes retained. |
| P4-05 Weight and threshold selection | `results/hybrid/xgb_if/weight_threshold_comparison.png`; configuration: `Get-Content results/hybrid/xgb_if/frozen_configuration.json` | Validation F1 curves for three weights; selected 0.75 supervised weight and threshold 0.55 | `phase4_05_weight_threshold.png` | Validation-only weighted-fusion threshold selection for XGBoost–Isolation Forest. |
| P4-06 Seven-model comparison table | `Import-Csv results/comparison/phase4/model_comparison.csv | Format-Table model_display_name, precision, recall, f1_score, false_positive_rate -AutoSize` | Four individual and three selected hybrids on 40,003 identical standard test records | `phase4_06_seven_model_table.png` | Standard-test comparison of all seven primary detection configurations. |
| P4-07 Performance comparison | `results/comparison/phase4/figures/precision_recall_f1_comparison.png` | Original 300-DPI precision, recall and F1 bars for all seven models | `phase4_07_performance_comparison.png` | Individual and hybrid performance at validation-selected operating thresholds. |
| P4-08 Combined ROC curves | `results/comparison/phase4/figures/combined_roc_curves.png` | Seven continuous-score ROC curves with AUC values | `phase4_08_combined_roc.png` | Continuous threat-score ROC curves on the common standard test set. |
| P4-09 False positive rates | `results/comparison/phase4/figures/false_positive_rate_comparison.png` | Benign false-positive rate for all seven primary configurations | `phase4_09_false_positives.png` | False-alert cost of individual and hybrid detection. |
| P4-10 Held-out DDoS results | `Import-Csv results/unseen_attack/unseen_attack_comparison.csv | Format-Table model_display_name, unseen_attacks_detected, unseen_attacks_missed, unseen_attack_recall, known_attack_recall, false_positive_rate -AutoSize` | 10,530 DDoS records per model, detected/missed counts and known/unseen recall | `phase4_10_held_out_ddos.png` | Held-out DDoS category evaluation with the category excluded from training and validation. |
| P4-11 Final validation selection | `Get-Content results/comparison/phase4/final_model_selection.md` | XGB + IF recommendation, separate best groups, observed RF held-out lead, costs and selection rule | `phase4_11_final_selection.png` | Final offline-dashboard recommendation based on standard validation performance; held-out results reported independently. |

Additional **essential original figures**, chapter Experimental Results and Analysis:

- Hybrid confusion matrices: `results/hybrid/rf_if/confusion_matrix.png`,
  `results/hybrid/xgb_if/confusion_matrix.png`, `results/hybrid/rf_ae/confusion_matrix.png`.
  Suggested report names: `phase4_12_rf_if_cm.png`, `phase4_13_xgb_if_cm.png`,
  `phase4_14_rf_ae_cm.png`. Caption: **[Model] standard-test confusion matrix at the frozen validation-selected threshold.**
- Held-out recall: `results/comparison/phase4/figures/unseen_attack_recall_comparison.png`.
  Suggested name: `phase4_15_unseen_recall.png`. Caption: **Recall on 10,530 held-out DDoS records for seven independently calibrated configurations.**
- Known versus held-out recall: `results/comparison/phase4/figures/known_vs_unseen_recall.png`.
  Suggested name: `phase4_16_known_unseen.png`. Caption: **Known-attack and held-out DDoS recall within the separate withholding experiment.**
- Recall/FPR tradeoff: `results/comparison/phase4/figures/unseen_recall_vs_false_positive_rate.png`.
  Suggested name: `phase4_17_unseen_tradeoff.png`. Caption: **Held-out DDoS recall against benign false-positive rate; FPR uses a logarithmic axis.**

Optional original images in the same comparison figures directory: accuracy,
precision-recall curves, false negatives, training cost, inference time, attack-category
recall and seven confusion matrices. Their filenames identify the exact metric;
use the filename as the suggested report-copy name and describe the standard test split
in the caption. Category supports are shown; do not generalize rare-category percentages.

The separate held-out individual logs, metrics, losses and original figures are under
`results/unseen_attack/individual/<model>/`; held-out hybrid evidence is under
`results/unseen_attack/hybrid/<hybrid>/`. Configuration subdirectories retain every
OR/AND/weighted candidate's metrics, reports, predictions and continuous curve tables.
No standard model or standard preprocessing object is used to fit the held-out models.

Redisplay all saved results, without retraining:

```powershell
Get-Content results/comparison/phase4/phase4_summary.md
Get-Content results/comparison/phase4/evaluation_log.txt
Get-Content results/comparison/phase4/research_findings.md
Get-Content results/comparison/phase4/phase4_verification.json
Get-Content results/unseen_attack/individual/autoencoder/training_log.txt
```

Regenerate Phase 4 figures from saved compact numerical results only:

```powershell
.\.venv\Scripts\python.exe -m scripts.regenerate_phase4_figures
```

This command loads neither raw data nor trained models. Full per-record prediction files
and large fitted models remain local and Git-ignored. Preserve the workspace for report
collection; committed source, hashes and compact evidence support reproducibility.
The final sequential guide will be completed after Phase 6, including dashboard evidence.

## Phase 5: dashboard collection after Phase 6

No screenshots are needed now. Keep the local fitted models and evidence folders.
Launch from the repository root and open `http://127.0.0.1:8501`:

```powershell
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py --server.port 8501
```

Use a desktop browser, preferably 1920×1080; 1366×768 was also inspected. Scroll to
the relevant section rather than shrinking text. Original graph images below should
be inserted into the report directly. The screenshots document the application UI.
Sample inference is inexpensive and does not retrain; all research results already
exist on disk. The final guide will integrate these entries into one Phase 6 sequence.

| Number and title | Exact navigation / action | Expected visible output | Suggested filename | Suggested caption | Chapter | Status |
| --- | --- | --- | --- | --- | --- | --- |
| P5-01 Dashboard overview | Sidebar → Overview; show the two summary panels | 2,830,743 source rows, 69 retained features, 2,273,097 benign and 557,646 malicious; selected XGBoost + IF with saved test metrics | `phase5_01_overview.png` | NetSentinels overview showing source dataset statistics and the validation-selected model's saved standard test results. | Implementation | Essential |
| P5-02 CSV upload interface | Sidebar → Traffic Analysis → Upload CSV; capture before selecting a file | Upload control, default model, score definition and schema expander | `phase5_02_upload_interface.png` | Offline network-flow CSV input with the selected hybrid detector and compatibility requirements. | Implementation | Essential |
| P5-03 Selected model and preview | Upload `data/samples/dashboard_sample.csv`; keep XGBoost + Isolation Forest selected; expand Input preview | Successful 200-row validation, 77 input columns, input values and threshold 0.55 | `phase5_03_csv_preview.png` | Validation and preview of compatible CICIDS2017 flow features before inference. | Implementation | Essential |
| P5-04 Completed prediction | On the same page click Analyze traffic; scroll to Prediction results | 200 analyzed, 132 benign, 68 malicious, 34.00% malicious; actual execution time; no ground-truth metrics for unlabeled sample | `phase5_04_prediction_summary.png` | Actual binary inference using the frozen XGBoost–Isolation Forest configuration. | Results and Discussion | Essential |
| P5-05 Suspicious flow records | Scroll to Flow records; Predicted label = Malicious; clear Search; retain the default minimum score | 68 matching malicious predictions, raw model scores and selected source fields | `phase5_05_suspicious_records.png` | Filtered suspicious flow records with model scores and original network features. | Implementation | Essential |
| P5-06 Prediction CSV export | Click Download all predictions; open `netsentinels_xgb_if_predictions.csv` in a CSV viewer, or use the PowerShell command below | 200 exported rows; predicted labels, scores, threshold, model ID and prefixed source fields | `phase5_06_prediction_export.png` | Downloadable per-flow inference output preserving scores, operating threshold and source data. | Implementation | Essential |
| P5-07 Seven-model comparison | Sidebar → Model Comparison; show the comparison table | Seven saved standard test configurations and all nine requested metrics | `phase5_07_model_comparison.png` | Standard test comparison of four individual and three hybrid detection configurations. | Results and Discussion | Essential |
| P5-08 Selected confusion matrix | Model Comparison → Detailed model results = XGBoost + Isolation Forest; scroll to confusion matrix | Original saved confusion matrix and selected detector metrics; use original PNG for report figure | `phase5_08_confusion_matrix_ui.png` | Dashboard access to the selected model's standard test confusion matrix. | Results and Discussion | Optional UI capture; original image essential |
| P5-09 Hybrid configurations | Sidebar → Hybrid Analysis; show configuration and OR/AND/weighted tables | Three component pairs, selected weights/thresholds, all 15 standard fusion candidates with real outcomes | `phase5_09_hybrid_analysis.png` | Frozen hybrid configurations and validation-selected fusion comparisons. | Results and Discussion | Essential |
| P5-10 Held-out attack comparison | Hybrid Analysis → scroll to Held-out DDoS experiment | 10,530 DDoS records, detections/misses and recall/FPR trade-offs from separately fitted models | `phase5_10_heldout_comparison.png` | Held-out DDoS detection and false-positive trade-offs, separate from standard inference. | Results and Discussion | Essential |
| P5-11 Dataset insights | Sidebar → Dataset Insights; capture source table and split summary; optional second capture of cleaning/features | Eight source filenames, original/eligible/sample counts, six split sizes and saved cleaning/feature information | `phase5_11_dataset_insights.png` | Dataset provenance, preprocessing summaries and experimental split sizes used by NetSentinels. | Dataset and Methodology | Essential |

For P5-06, display the real browser export in PowerShell:

```powershell
$predictionExport = Join-Path $env:USERPROFILE 'Downloads/netsentinels_xgb_if_predictions.csv'
Import-Csv -LiteralPath $predictionExport | Select-Object -First 12 row_number,predicted_label,model_score,threshold,model | Format-Table
(Import-Csv -LiteralPath $predictionExport).Count
```

Use the browser's actual saved filename if it adds a duplicate-download suffix.
The Provided sample option is an equivalent input-only demo when file upload is
inconvenient; P5-03 specifically documents upload. Valid/invalid uploads were tested
through Streamlit AppTest. Browser picker automation failed during development;
that limitation is recorded honestly in `results/dashboard/phase5/browser_qa.md`.

Redisplay saved verification and sample predictions without inference:

```powershell
$phase5Run = (Get-Content results/dashboard/phase5/LATEST.json | ConvertFrom-Json).run
Get-Content "$phase5Run/verification_log.txt"
Get-Content "$phase5Run/verification.json"
Import-Csv "$phase5Run/sample_predictions/xgb_if.csv" | Select-Object -First 12 | Format-Table
Get-ChildItem "$phase5Run/figures" -Filter '*.png'
```

Original dashboard PNGs are in `$phase5Run/figures/`: `01_original_classes.png`,
`02_original_attack_categories.png`, `03_standard_performance.png`,
`04_standard_fpr.png`, `05_standard_roc.png`, `06_standard_pr.png`,
`07_heldout_recall.png`, `08_heldout_tradeoff.png`,
`09_sample_prediction_distribution.png`, `10_sample_score_distribution.png`.
All ten are 300 DPI. Their source manifest identifies saved tables and sample scores.
The sample graphs describe predictions, not known true traffic classes.
Use `results/hybrid/xgb_if/confusion_matrix.png` for the selected original matrix;
individual matrices are `results/individual/<model>/confusion_matrix.png`.
Use existing `results/dataset/figures/` images for cleaning and dataset figures.

Regenerate the ten dashboard graphs into a new timestamped directory, without
preprocessing, model loading, inference or retraining:

```powershell
.\.venv\Scripts\python.exe -m scripts.export_dashboard_figures
```

Earlier exports and experiments are retained. No fabricated terminal output,
screenshots or research values are needed for these captures.

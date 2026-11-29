# Final screenshot collection guide

Collect after Phase 6 from the retained workspace. **Essential set: 15 captures. Nine additional captures are optional.** Avoid redundant views. Earlier phase instructions are preserved in [the archive](archive/SCREENSHOT_GUIDE_PHASES_1_TO_5.md).

Commands use PowerShell at the repository root and display saved evidence without training. Launch the dashboard once:

```powershell
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py --server.port 8501
```

Open <http://127.0.0.1:8501>. Maximize the browser; 1920×1080 and 1366×768 were checked. Capture real output with Windows Snipping Tool (`Win+Shift+S`). Save suggested filenames under `report_assets/screenshots/`. Include the command with terminal output, avoid unrelated windows and disclose any username redaction. No fabricated screenshots are supplied. Retain local models for inference; reading logs requires no models.

## Project implementation

### 01. Repository organization — Essential

- Command: `Get-ChildItem -Force | Where-Object { $_.Name -notin @('.git','.venv','tmp') } | Select-Object Mode,Name`
- Expected: source, scripts, tests, dashboard, results, report_assets and documentation.
- Filename: `01_repository_organization.png`
- Caption: “NetSentinels source, dashboard and experimental evidence organization.”
- Report section: Chapter 4 — System implementation.

### 02. Recorded software environment — Optional

- Command: `Get-Content results/comparison/environment_phase3.json`
- Expected: recorded Python/package versions and successful imports from the actual experiment environment.
- Filename: `02_execution_environment.png`
- Caption: “Recorded software environment for the individual model experiments.”
- Report section: Chapter 4 — Implementation environment.

## Dataset preparation

### 03. Dataset accounting — Essential

- Commands: `Import-Csv report_assets/tables/01_dataset_summary.csv | Format-Table`; `Import-Csv report_assets/tables/03_data_cleaning.csv | Format-Table`
- Expected: 2,830,743 original → 2,520,966 eligible → 200,000 sampled, with disjoint cleaning counts. Show the key rows if the second table is long.
- Filename: `03_dataset_accounting.png`
- Caption: “Actual CICIDS2017 record accounting through cleaning and sampling.”
- Report section: Chapter 3 — Dataset and preprocessing.

### 04. Splits and preprocessing audit — Essential

- Command: `Get-Content results/final/20261129T095037080664Z/dataset_log.txt | Select-String 'PASS'`
- Expected: standard 120,000/39,997/40,003; held-out 113,682/37,891/48,427; 69 features, train-only statistics, zero exact overlap and raw-hash checks.
- Filename: `04_split_preprocessing_audit.png`
- Caption: “Independent verification of split counts and training-only preprocessing.”
- Report section: Chapter 3 — Experimental protocol.

### 05. Attack-category supports — Optional

- Command: `Import-Csv results/dataset/dataset_distribution.csv | Where-Object stage -eq 'sampled' | Format-Table attack_category,records`
- Expected: BENIGN and 14 attack categories with their actual sampled supports.
- Filename: `05_attack_category_supports.png`
- Caption: “Sampled category supports, including rare attacks.”
- Report section: Chapter 3 — Dataset composition.

## Individual model implementation

### 06. Four saved-model verification results — Essential

- Command: `Get-Content results/final/20261129T095037080664Z/standard_individual_log.txt | Select-String 'PASS'`
- Expected: RF, XGBoost, IF and AE pass saved-hash, threshold, fit-population, score and figure checks.
- Filename: `06_individual_model_verification.png`
- Caption: “Verification of fitted individual detectors against saved predictions and metrics.”
- Report section: Chapter 4 — Individual models.

### 07. Autoencoder history evidence — Optional

- Commands: `Import-Csv results/individual/autoencoder/training_history.csv | Select-Object -Last 6 | Format-Table`; `Get-Content results/individual/autoencoder/training_state.json`
- Expected: actual final epochs, training/benign-validation losses and restored best epoch.
- Filename: `07_autoencoder_training_history.png`
- Caption: “Preserved Autoencoder loss history and validation stopping state.”
- Report section: Chapter 4 — Autoencoder implementation. Use the original PNG for the loss graph.

## Hybrid model implementation

### 08. Frozen hybrid configuration — Essential

- Command: `Get-Content results/hybrid/xgb_if/frozen_configuration.json`
- Expected: selected weighted fusion, supervised weight 0.75, threshold 0.55 and validation normalization.
- Filename: `08_frozen_hybrid_configuration.png`
- Caption: “Validation-frozen XGBoost + Isolation Forest configuration.”
- Report section: Chapter 4 — Hybrid intrusion detection.

### 09. Fusion candidate search — Optional

- Command: `Import-Csv results/hybrid/xgb_if/validation_configurations.csv | Format-Table configuration_id,f1_score,false_positive_rate,recall,selected_threshold`
- Expected: five OR/AND/weighted candidate rows, with selection based on validation.
- Filename: `09_validation_fusion_candidates.png`
- Caption: “Validation comparison of Boolean and weighted fusion strategies.”
- Report section: Chapter 5 — Fusion evaluation.

## Experimental results

### 10. Seven-model comparison — Essential

- Command: `Import-Csv results/comparison/phase4/model_comparison.csv | Format-Table model,precision,recall,f1_score,false_positive_rate`
- Expected: seven saved results. CSV rates are fractions; 0.996358 corresponds to 99.6358%.
- Filename: `10_standard_seven_model_results.png`
- Caption: “Common-test comparison of four individual detectors and three hybrids.”
- Report section: Chapter 5 — Standard experiment.

### 11. Held-out DDoS comparison — Essential

- Command: `Import-Csv results/comparison/phase4/unseen_attack_comparison.csv | Format-Table model,unseen_attacks_detected,unseen_attacks_missed,unseen_attack_recall,false_positive_rate`
- Expected: 10,530 DDoS records per model; RF detects 6,702 and XGBoost+IF 6,620. Rates remain fractional.
- Filename: `11_heldout_ddos_results.png`
- Caption: “Held-out DDoS detection with DDoS absent from training and validation.”
- Report section: Chapter 5 — Held-out attack evaluation.

### 12. Final validation-based selection — Essential

- File: open `results/comparison/phase4/final_model_selection.md` in Markdown preview.
- Expected: selection criterion and best supervised XGBoost, unsupervised AE, hybrid/final XGBoost+IF. Historical dashboard status refers to Phase 4.
- Filename: `12_final_model_selection.png`
- Caption: “Final model recommendation determined from standard validation performance.”
- Report section: Chapter 5 — Model selection.

## Dashboard implementation

For prediction views, use **Traffic Analysis → Provided sample → XGBoost + Isolation Forest → Analyze traffic**, unless stated otherwise. The sample is input-only: ground-truth metrics should not appear. This small inference does not train models.

### 13. Dashboard overview — Essential

- Page: sidebar **Overview**, top section.
- Expected: project heading, dataset counts, saved metrics and selected detector explanation.
- Filename: `13_dashboard_overview.png`
- Caption: “Overview of the saved research evidence and selected detector.”
- Report section: Chapter 4 — Dashboard implementation.

### 14. CSV upload and preview — Essential

- Page: **Traffic Analysis → Upload CSV**, choose `data/samples/dashboard_sample.csv`; capture the selected file and preview before inference.
- Expected: real accepted file with 200 rows and 77 required features. Browser file-picker automation previously failed; this capture must show your own successful upload. If using Provided sample, describe it as such instead.
- Filename: `14_csv_upload_preview.png`
- Caption: “Compatible flow-feature CSV accepted and previewed before inference.”
- Report section: Chapter 4 — Input validation.

### 15. Prediction summary and distribution — Essential

- Page: **Traffic Analysis → Analyze traffic**, prediction summary.
- Expected: 200 analyzed, 132 benign and 68 malicious (34%), distribution and fixed threshold explanation.
- Filename: `15_prediction_summary.png`
- Caption: “Actual saved-model inference on the supplied 200-record sample.”
- Report section: Chapter 4 — Prediction output.

### 16. Score distribution view — Optional

- Page: **Traffic Analysis**, score histogram below the summary.
- Expected: sample-score distribution and threshold 0.55; fusion scores are not calibrated probabilities.
- Filename: `16_score_distribution_view.png`
- Caption: “Dashboard presentation of fusion scores and the frozen decision threshold.”
- Report section: Chapter 4 — Result presentation. Insert the exported PNG for a research graph.

### 17. Suspicious-record filter — Essential

- Page: **Traffic Analysis**, set the prediction filter to **Malicious**; reset other filters and retain the full score range.
- Expected: 68 malicious sample records, selected feature columns and filtered-row count.
- Filename: `17_malicious_record_filter.png`
- Caption: “Filtering actual predictions to inspect suspicious traffic records.”
- Report section: Chapter 4 — Traffic inspection.

### 18. Prediction export — Optional

- Page: **Traffic Analysis → Download all predictions**; open the real downloaded `netsentinels_xgb_if_predictions.csv` in a spreadsheet/text viewer.
- Expected: 200 rows with input fields, model identity, scores, threshold and predicted labels.
- Filename: `18_prediction_csv_export.png`
- Caption: “Exported predictions with original inputs, scores and thresholds.”
- Report section: Chapter 4 — Prediction export.

### 19. Invalid CSV feedback — Optional

- Create scratch directory if absent: `New-Item -ItemType Directory -Force tmp | Out-Null`. Then create fixture: `'example_only' + "`n" + '1' | Set-Content tmp/invalid_schema_demo.csv`
- Page: **Traffic Analysis → Upload CSV**, select that fixture.
- Expected: a clear missing-feature error and no prediction result. This is deliberately invalid test input, not experimental data.
- Filename: `19_invalid_csv_feedback.png`
- Caption: “Schema validation rejects input without required flow features.”
- Report section: Chapter 6 — Functional testing.

### 20. Model comparison page — Essential

- Page: sidebar **Model Comparison**, standard results chart/table.
- Expected: all seven saved results and the validation-selected row, readable metric names and model labels.
- Filename: `20_dashboard_model_comparison.png`
- Caption: “Dashboard comparison of the seven evaluated detectors.”
- Report section: Chapter 4 — Research dashboard.

### 21. Hybrid analysis page — Essential

- Page: sidebar **Hybrid Analysis**, fusion/held-out results section; choose one readable view instead of redundant captures.
- Expected: actual fusion evidence and held-out recall/FPR with the withholding limitation.
- Filename: `21_dashboard_hybrid_analysis.png`
- Caption: “Hybrid fusion and held-out attack tradeoffs in the research dashboard.”
- Report section: Chapter 4 — Research dashboard.

### 22. Dataset insights page — Optional

- Page: sidebar **Dataset Insights**, accounting/splits section.
- Expected: original/sampled counts, category distributions and preprocessing/split explanation.
- Filename: `22_dashboard_dataset_insights.png`
- Caption: “Dataset insights grounded in actual cleaning and split evidence.”
- Report section: Chapter 4 — Research dashboard.

## Final system testing

### 23. Final tests and audit status — Essential

- Commands: `Get-Content results/final/20261129T095037080664Z/functional_tests_log.txt -Tail 8`; `Get-Content results/final/20261129T095037080664Z/verification.json`
- Expected: **Ran 21 tests … OK**, all five audit steps exit 0 and status passed. Timestamp/durations are from the real run.
- Filename: `23_final_verification.png`
- Caption: “Final passing dataset, model, hybrid and functional verification.”
- Report section: Chapter 6 — System testing.

### 24. Dashboard/direct inference parity — Optional

- Command: `Get-Content results/final/20261129T095037080664Z/functional_tests_log.txt | Select-String 'test_sample_inference_filters_and_downloads|test_all_seven_match_saved_predictions|test_dashboard_research_metrics_match_sources|^ok$'`
- Expected: named prediction/metric parity tests and actual success output. `tests/test_dashboard.py` compares sample scores and labels with direct inference, including filters/exports.
- Filename: `24_dashboard_direct_inference_parity.png`
- Caption: “Dashboard consistency with direct inference and saved experimental metrics.”
- Report section: Chapter 6 — Consistency testing.

## Insert original figures directly

Do not screenshot confusion matrices, research plots or system diagrams. The [asset index](README.md) links all 30 original 300-DPI PNGs and the CSV/Markdown tables. SVG diagram copies allow scalable insertion. Suggested placement:

| File under `report_assets/figures/` | Suggested caption | Report section |
| --- | --- | --- |
| `system_architecture.png` | Implemented local NetSentinels architecture. | Chapter 3 — Design |
| `system_preprocessing.png` | Dataset preparation and separate experimental protocols. | Chapter 3 — Methodology |
| `system_hybrid.png` | Validation calibration and frozen hybrid inference. | Chapter 3 — Hybrid method |
| `dataset_class_distribution.png`, `dataset_attack_categories.png` | Original and sampled class/category distributions. | Chapter 3 — Dataset |
| `feature_correlation.png` | Training-only correlation for the selected feature subset. | Chapter 3 — EDA |
| `preprocessing_counts.png` | Actual preprocessing record accounting. | Chapter 3 — Preprocessing |
| `standard_<model>_confusion_matrix.png` | Named model's common-test confusion matrix. | Chapter 5 — Evaluation |
| `autoencoder_training_validation_loss.png` | Training and benign-validation reconstruction loss. | Chapter 5 — Training behavior |
| `isolation_forest_anomaly_distribution.png`, `autoencoder_reconstruction_distribution.png` | Actual anomaly-score distributions by binary class. | Chapter 5 — Anomaly detection |
| `accuracy_comparison.png`, `precision_recall_f1_comparison.png` | Standard-test metrics across seven models. | Chapter 5 — Comparison |
| `combined_roc_curves.png`, `combined_precision_recall_curves.png` | Continuous-score ROC and precision–recall curves. | Chapter 5 — Comparison |
| `false_positive_rate_comparison.png`, `false_negative_rate_comparison.png` | False-positive and false-negative tradeoffs. | Chapter 5 — Error analysis |
| `standard_<hybrid>_fusion_comparison.png` | Named hybrid's validation/test fusion evidence. | Chapter 5 — Fusion |
| `inference_time_comparison.png` | Warmed batch-scoring time excluding loading/preprocessing/I/O. | Chapter 5 — Cost |
| `unseen_attack_recall_comparison.png`, `known_vs_unseen_recall.png`, `unseen_recall_vs_false_positive_rate.png` | Held-out DDoS recall and benign false-positive tradeoffs. | Chapter 5 — Held-out evaluation |

Choose relevant figures rather than inserting every similar plot. Original dashboard-demo charts are under the run in `results/dashboard/phase5/LATEST.json`; these concern the small demonstration sample, not test performance. [Regeneration commands](../README.md#reproduce-or-reuse-experiments) use saved numerical results without retraining. Preserve this workspace and its ignored full predictions/models until report collection is complete.

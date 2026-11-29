# NetSentinels: final experimental results

NetSentinels is an offline binary intrusion-detection project using CICIDS2017 flow CSVs, four individual detectors, three two-component hybrids and a five-page local Streamlit dashboard. Phases 1–6 are implemented and verified. This document consolidates saved evidence; it is not a research paper. No detector was retrained during final verification.

## Dataset and preprocessing

The eight MachineLearningCSV files contain **2,830,743 records** (2,273,097 benign, 557,646 malicious). Removing 7,020 conflicting-category records and 302,757 other redundant normalized records leaves 2,520,966 eligible unique rows. Deterministic category-aware sampling produces 200,000 records: 158,181 benign and 41,819 malicious. The category floor is up to 1,000 available records and the seed is 42. Sampling deliberately changes class proportions. Sources: [dataset summary](results/dataset/dataset_summary.json), [cleaning table](report_assets/tables/03_data_cleaning.csv), [distribution](report_assets/tables/02_attack_categories.csv).

Categories are BENIGN, Bot, DDoS, DoS GoldenEye, DoS Hulk, DoS Slowhttptest, DoS slowloris, FTP-Patator, Heartbleed, Infiltration, PortScan, SSH-Patator, Web Attack – Brute Force, Web Attack – Sql Injection and Web Attack – XSS. Canonical strings and each support appear in the distribution table; original source labels are retained separately.

The source has 78 numeric features. The duplicated header-length column is removed after full-source equality verification, leaving 77 candidate inputs. Eight training-constant features are removed, leaving 69 model features in each protocol. The scan finds 1,358 missing values, 4,376 infinite values and no invalid nonnumeric values. Infinity becomes missing; each experiment's median imputer and scaler fit training rows only. RF, XGBoost and IF use imputed unscaled features; AE uses the standardized view. Labels and source coordinates never enter model inputs. [Preprocessing methodology](results/dataset/preprocessing_summary.md) and [feature decisions](results/dataset/feature_list.csv) record the exact operations.

| Protocol | Train | Validation | Test | Test composition |
| --- | ---: | ---: | ---: | --- |
| Standard | 120,000 | 39,997 | 40,003 | 31,636 benign; 8,367 malicious |
| Held-out DDoS | 113,682 | 37,891 | 48,427 | 31,636 benign; 6,261 known attacks; 10,530 DDoS |

Splits use category-stratified unique feature groups. DDoS is absent from held-out training and validation. Separate preprocessing is fitted for the held-out protocol. Raw, imputed and scaled exact-feature overlap is zero within each protocol. The protocols share one source pool and are not external independent datasets. [Split table](report_assets/tables/04_dataset_splits.csv), [withholding protocol](results/dataset/unseen_attack_protocol.json), [final dataset audit](results/final/20261129T095037080664Z/dataset_log.txt).

## Executed configurations

All individual runs use seed 42 and up to four CPU workers. RF uses 120 trees, maximum depth 20, minimum leaf size 2, balanced-subsample weights and 0.8 bootstrap sampling. XGBoost uses 160 estimators, depth 5, learning rate 0.08, minimum child weight 3, row/column subsampling 0.8, lambda 1 and CPU histogram training. Its positive-class weight comes from the training split. Validation early stopping with patience 15 was configured; the standard run's best iteration is 159 (160 rounds), so it did not stop early.

IF uses 100 trees, maximum sample size 1,024 and automatic contamination. IF and AE fit only benign training records (94,909 in the standard protocol). AE is an sklearn MLPRegressor reconstruction network, **69 → 64 → 32 → 16 → 32 → 64 → 69**, with ReLU hidden layers, identity output, Adam, batch size 256, learning rate 0.001 and alpha 0.0001. It completed 20 epochs and restored epoch 19 based on independent benign-validation MSE. Saved histories distinguish plain reconstruction MSE from sklearn's regularized internal objective. Sources: [all parameters](report_assets/tables/05_model_hyperparameters.csv), [AE training state](results/individual/autoencoder/training_state.json), [XGBoost state](results/individual/xgboost/training_state.json).

RF/XGBoost score the positive class; IF uses negative score_samples; AE uses mean squared reconstruction error. Validation labels select individual thresholds by F1, lower FPR, then higher recall. The anomaly pipelines therefore use unlabeled benign fitting but are not end-to-end label-free systems. [Frozen individual thresholds and logs](EXPERIMENT_INDEX.md#final-evidence-links).

Hybrids pair RF+IF, XGBoost+IF and RF+AE. Each protocol evaluates OR, AND and weighted fusion with supervised weights 0.25, 0.50 and 0.75. OR/AND preserve individual decisions through threshold-centered max/min margins. Weighted fusion uses the supervised probability plus an anomaly score normalized by validation-only 1st/99th percentiles and clipped to [0,1]. All three selected standard hybrids use weight 0.75; their thresholds are 0.40, 0.55 and 0.35 respectively. Configurations and thresholds are frozen before test scoring. [All 30 candidate rows](report_assets/tables/08_fusion_comparison.csv), [implemented fusion](src/models/hybrid.py), [hybrid diagram](report_assets/figures/system_hybrid.png).

## Standard test results: four individuals and three hybrids

Every model below uses the same 40,003 test records. Positive means malicious. Rates are percentages; thresholds are native scores. Values are rounded only for presentation. Full precision, per-category detection and timing are in [the seven-model CSV](results/comparison/phase4/model_comparison.csv) and [attack-wise CSV](results/comparison/phase4/attack_wise_performance.csv).

| Model | Accuracy % | Precision % | Recall % | F1 % |
| --- | --- | --- | --- | --- |
| Random Forest | 99.8275 | 99.3576 | 99.8207 | 99.5886 |
| XGBoost | 99.8425 | 99.5229 | 99.7251 | 99.6239 |
| Isolation Forest | 84.6637 | 67.8104 | 50.7828 | 58.0742 |
| Autoencoder | 86.2685 | 72.9920 | 54.5237 | 62.4205 |
| Random Forest + Isolation Forest | 99.8250 | 99.4989 | 99.6654 | 99.5820 |
| XGBoost + Isolation Forest | 99.8475 | 99.5348 | 99.7371 | 99.6358 |
| Random Forest + Autoencoder | 99.8350 | 99.4873 | 99.7251 | 99.6061 |

| Model | ROC-AUC % | AP % | FPR % | FNR % | Threshold |
| --- | --- | --- | --- | --- | --- |
| Random Forest | 99.9936 | 99.9756 | 0.1707 | 0.1793 | 0.35 |
| XGBoost | 99.9934 | 99.9728 | 0.1264 | 0.2749 | 0.7 |
| Isolation Forest | 80.6087 | 59.3601 | 6.3756 | 49.2172 | 0.475617 |
| Autoencoder | 87.2685 | 72.4292 | 5.3357 | 45.4763 | 0.0591634 |
| Random Forest + Isolation Forest | 99.9845 | 99.9497 | 0.1328 | 0.3346 | 0.4 |
| XGBoost + Isolation Forest | 99.9882 | 99.9514 | 0.1233 | 0.2629 | 0.55 |
| Random Forest + Autoencoder | 99.9895 | 99.9551 | 0.1359 | 0.2749 | 0.35 |

AP is sklearn average_precision_score on continuous scores, not trapezoidal PR-AUC. ROC-AUC also uses continuous scores, not binary predictions. Confusion counts independently recomputed from saved predictions:

| Model | TP | TN | FP | FN |
| --- | --- | --- | --- | --- |
| Random Forest | 8352 | 31582 | 54 | 15 |
| XGBoost | 8344 | 31596 | 40 | 23 |
| Isolation Forest | 4249 | 29619 | 2017 | 4118 |
| Autoencoder | 4562 | 29948 | 1688 | 3805 |
| Random Forest + Isolation Forest | 8339 | 31594 | 42 | 28 |
| XGBoost + Isolation Forest | 8345 | 31597 | 39 | 22 |
| Random Forest + Autoencoder | 8344 | 31593 | 43 | 23 |

## Held-out DDoS results

Fresh component fits and separate preprocessing use the held-out training split. All 10,530 sampled DDoS records are withheld from training and validation. Known attack recall uses the other 6,261 malicious test records; FPR uses 31,636 benign records; overall F1 uses all 48,427 records. [Authoritative held-out table](results/comparison/phase4/unseen_attack_comparison.csv).

| Model | DDoS detected | DDoS missed | DDoS recall % | Known recall % | Overall F1 % | FPR % |
| --- | --- | --- | --- | --- | --- | --- |
| Random Forest | 6702 | 3828 | 63.6467 | 99.7285 | 86.9151 | 0.1675 |
| XGBoost | 6441 | 4089 | 61.1681 | 99.6806 | 85.9593 | 0.1075 |
| Isolation Forest | 5296 | 5234 | 50.2944 | 46.9893 | 61.9771 | 4.9153 |
| Autoencoder | 6275 | 4255 | 59.5916 | 48.8740 | 69.3639 | 2.4972 |
| Random Forest + Isolation Forest | 6699 | 3831 | 63.6182 | 99.5049 | 86.8943 | 0.1201 |
| XGBoost + Isolation Forest | 6620 | 3910 | 62.8680 | 99.7285 | 86.6467 | 0.1201 |
| Random Forest + Autoencoder | 6699 | 3831 | 63.6182 | 99.5528 | 86.8998 | 0.1264 |

Random Forest has the highest observed DDoS recall, 63.6467%. XGBoost+IF recalls 62.8680%, versus 61.1681% for XGBoost alone. These results describe one withheld attack category in one dataset, not demonstrated real-world zero-day detection. They do not change the standard validation-based recommendation.

## Final recommendation and hybrid tradeoffs

**Best supervised: XGBoost. Best unsupervised: Autoencoder. Best hybrid and final recommendation: XGBoost + Isolation Forest.** All four labels use standard validation F1, lower FPR and higher recall, with fewer components and a fixed model ID breaking exact final ties. The [frozen selection record](results/comparison/phase4/final_model_selection.json) predates dashboard implementation; its historical dashboard flag describes Phase 4 only.

XGBoost+IF validation F1 is 99.7550%, versus XGBoost's 99.7491%: a gain of only 0.00596 percentage points. Its standard-test F1 is 99.6358%, versus 99.6239%; it makes one fewer false positive and one fewer false negative. Its test ROC-AUC and AP are slightly lower than XGBoost alone, so thresholded improvement is not uniform improvement in ranking quality.

RF+IF has 13 more standard-test false negatives than RF despite 12 fewer false positives; its F1 falls slightly. RF+AE has eight more false negatives and 11 fewer false positives, producing a small F1 increase. Both RF hybrids detect three fewer held-out DDoS records than RF. XGBoost+IF detects 179 more DDoS records than XGBoost, but increases held-out benign false positives by four. No statistical significance, universal superiority or production readiness is inferred. [Signed changes and timing ratios](report_assets/tables/14_hybrid_advantages.csv).

## Computational cost

| Model | Fit / calibration s | Reused component fit s | Total accounted s | 40,003-row scoring s |
| --- | --- | --- | --- | --- |
| Random Forest | 6.50202 | 0 | 6.50202 | 0.083567 |
| XGBoost | 5.84149 | 0 | 5.84149 | 0.0238019 |
| Isolation Forest | 0.49474 | 0 | 0.49474 | 0.188585 |
| Autoencoder | 20.1316 | 0 | 20.1316 | 0.0758452 |
| Random Forest + Isolation Forest | 4.27696 | 6.99676 | 11.2737 | 0.254445 |
| XGBoost + Isolation Forest | 4.39488 | 6.33623 | 10.7311 | 0.212087 |
| Random Forest + Autoencoder | 4.30763 | 26.6336 | 30.9412 | 0.163091 |

For individuals, the first timing column is detector fitting; for hybrids it is incremental fusion calibration. Reused component fitting is reported separately and is not new training. Total accounted cost is component fitting plus calibration. Scoring is the median of three warmed full-test passes, excluding preprocessing, artifact loading and I/O; hybrid scoring includes both scorers and fusion. Different measurement sessions and machine conditions limit comparison. [Full cost table](report_assets/tables/13_computational_cost.csv).

Selected XGBoost+IF scores 40,003 rows in 0.212087 seconds versus 0.023802 seconds for the earlier XGBoost-only measurement, an observed 8.91× ratio. RF+IF and RF+AE ratios against RF are 3.04× and 1.95×. These are batch-scoring observations, not end-to-end dashboard latency guarantees. XGBoost alone remains a reasonable lower-cost alternative when the small hybrid gain is not worthwhile.

## Final verification and evidence retention

The [immutable final audit](results/final/20261129T095037080664Z/verification.json) passed raw hashes, train-only preprocessing statistics, split counts/absence constraints, all saved test scores for both individual protocols, all hybrid configurations, continuous-score metrics, threshold/fusion selection and 21 functional tests. Tests include all five dashboard pages, valid/invalid uploads through Streamlit AppTest, export/filter behavior, displayed metrics against source files, and sample prediction parity with direct inference. The actual 200-row default sample produces 132 benign and 68 malicious predictions. [Test log](results/final/20261129T095037080664Z/functional_tests_log.txt), [dashboard verification](results/dashboard/phase5/LATEST.json), [browser observations](results/dashboard/phase5/browser_qa.md).

The browser layout was checked at 1366×768 and 1920×1080; the sample was analyzed and its real downloaded CSV checked. Browser file-picker automation failed, so browser-upload success is not claimed; upload logic was exercised through the actual Streamlit AppTest uploader. No screenshots or terminal output are fabricated.

Fourteen CSV/Markdown table pairs, 30 original 300-DPI PNGs (including three system diagrams), diagram SVGs and source hashes are indexed in [report assets](report_assets/README.md). Read saved logs and regenerate figures without retraining using [README commands](README.md#reproduce-or-reuse-experiments). The [final screenshot guide](report_assets/SCREENSHOT_GUIDE.md) supplies the manageable capture sequence and original figures to insert directly. The eight raw CSVs and four Phase 2 processed files were later added through Git LFS at the user's request. Full record-level predictions and fitted detectors remain locally available and Git-ignored; completion manifests contain their hashes. A clean clone needs the LFS objects and separately restored detectors for full inference.

## Limitations and incomplete experiments

All requested standard and held-out experiments and Phase 6 checks completed; no requested experiment remains pending. No new algorithm or dependency was added in Phase 6. Historical evidence and earlier unsuccessful environment/browser attempts remain identified separately.

- Related flows from one capture/day may still correlate across splits despite exact-duplicate exclusion. Temporal or external-dataset independence has not been established.
- Rare-category supports are small, sampling changes prevalence, and only one seed and one held-out category were evaluated. No confidence intervals or multi-seed significance claim is supported.
- IF/AE fitting is benign-only, but threshold calibration uses labeled validation; normalization/clipping and fixed thresholds may respond poorly to distribution shift.
- The dashboard accepts compatible flow-feature CSVs, makes binary decisions, and provides offline analysis. It does not extract live packets or infer attack categories. Fusion/anomaly scores are not calibrated probabilities; supervised probabilities are also uncalibrated estimates.
- Timings exclude preprocessing/loading/I/O; deployment, adversarial robustness and real-world zero-day detection were not evaluated.
- The supplied local artifacts must be retained for full audits/inference. Only trusted joblib artifacts should be loaded. New raw-data/model runs must be performed in a separate checkout/output archive to preserve these completed results.

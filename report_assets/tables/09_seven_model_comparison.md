# Seven-model standard-test comparison

Same 40,003 test records. Settings were frozen on validation; timing is machine-specific.

| model | model display name | accuracy (%) | precision (%) | recall (%) | f1 score (%) | roc auc (%) | average precision (%) | false positive rate (%) | false negative rate (%) | selected threshold | inference time seconds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| random_forest | Random Forest | 99.8275 | 99.3576 | 99.8207 | 99.5886 | 99.9936 | 99.9756 | 0.1707 | 0.1793 | 0.35 | 0.083567 |
| xgboost | XGBoost | 99.8425 | 99.5229 | 99.7251 | 99.6239 | 99.9934 | 99.9728 | 0.1264 | 0.2749 | 0.7 | 0.0238019 |
| isolation_forest | Isolation Forest | 84.6637 | 67.8104 | 50.7828 | 58.0742 | 80.6087 | 59.3601 | 6.3756 | 49.2172 | 0.475617 | 0.188585 |
| autoencoder | Autoencoder | 86.2685 | 72.9920 | 54.5237 | 62.4205 | 87.2685 | 72.4292 | 5.3357 | 45.4763 | 0.0591634 | 0.0758452 |
| rf_if | Random Forest + Isolation Forest | 99.8250 | 99.4989 | 99.6654 | 99.5820 | 99.9845 | 99.9497 | 0.1328 | 0.3346 | 0.4 | 0.254445 |
| xgb_if | XGBoost + Isolation Forest | 99.8475 | 99.5348 | 99.7371 | 99.6358 | 99.9882 | 99.9514 | 0.1233 | 0.2629 | 0.55 | 0.212087 |
| rf_ae | Random Forest + Autoencoder | 99.8350 | 99.4873 | 99.7251 | 99.6061 | 99.9895 | 99.9551 | 0.1359 | 0.2749 | 0.35 | 0.163091 |

Sources: [model_comparison.csv](../../results/comparison/phase4/model_comparison.csv).

CSV retains original fractional rates; Markdown percentage columns are labeled explicitly.

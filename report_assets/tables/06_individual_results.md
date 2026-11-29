# Four individual standard-test results

Same 40,003 test records. Settings were frozen on validation; timing is machine-specific.

| model | model display name | accuracy (%) | precision (%) | recall (%) | f1 score (%) | roc auc (%) | average precision (%) | false positive rate (%) | false negative rate (%) | selected threshold | inference time seconds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| random_forest | Random Forest | 99.8275 | 99.3576 | 99.8207 | 99.5886 | 99.9936 | 99.9756 | 0.1707 | 0.1793 | 0.35 | 0.083567 |
| xgboost | XGBoost | 99.8425 | 99.5229 | 99.7251 | 99.6239 | 99.9934 | 99.9728 | 0.1264 | 0.2749 | 0.7 | 0.0238019 |
| isolation_forest | Isolation Forest | 84.6637 | 67.8104 | 50.7828 | 58.0742 | 80.6087 | 59.3601 | 6.3756 | 49.2172 | 0.475617 | 0.188585 |
| autoencoder | Autoencoder | 86.2685 | 72.9920 | 54.5237 | 62.4205 | 87.2685 | 72.4292 | 5.3357 | 45.4763 | 0.0591634 | 0.0758452 |

Sources: [model_comparison.csv](../../results/comparison/phase4/model_comparison.csv).

CSV retains original fractional rates; Markdown percentage columns are labeled explicitly.

# Three selected hybrid standard-test results

Same 40,003 test records. Settings were frozen on validation; timing is machine-specific.

| model | model display name | accuracy (%) | precision (%) | recall (%) | f1 score (%) | roc auc (%) | average precision (%) | false positive rate (%) | false negative rate (%) | selected threshold | inference time seconds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| rf_if | Random Forest + Isolation Forest | 99.8250 | 99.4989 | 99.6654 | 99.5820 | 99.9845 | 99.9497 | 0.1328 | 0.3346 | 0.4 | 0.254445 |
| xgb_if | XGBoost + Isolation Forest | 99.8475 | 99.5348 | 99.7371 | 99.6358 | 99.9882 | 99.9514 | 0.1233 | 0.2629 | 0.55 | 0.212087 |
| rf_ae | Random Forest + Autoencoder | 99.8350 | 99.4873 | 99.7251 | 99.6061 | 99.9895 | 99.9551 | 0.1359 | 0.2749 | 0.35 | 0.163091 |

Sources: [model_comparison.csv](../../results/comparison/phase4/model_comparison.csv).

CSV retains original fractional rates; Markdown percentage columns are labeled explicitly.

# Validation-only final model selection

Standard validation only: F1 descending, FPR ascending, recall descending; exact quality ties prefer fewer components as a compute-cost proxy, then fixed model ID. Test performance never changes the recommendation.

| model | model display name | validation f1 score (%) | validation false positive rate (%) | validation recall (%) | component count | final recommended | best supervised model | best unsupervised model | best hybrid model |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| random_forest | Random Forest | 99.5698 | 0.1391 | 99.6651 | 1 | False | False | False | False |
| xgboost | XGBoost | 99.7491 | 0.0917 | 99.8445 | 1 | False | True | False | False |
| isolation_forest | Isolation Forest | 58.3294 | 6.6222 | 51.4891 | 1 | False | False | False | False |
| autoencoder | Autoencoder | 62.6380 | 5.6170 | 55.2924 | 1 | False | False | True | False |
| rf_if | Random Forest + Isolation Forest | 99.5450 | 0.0885 | 99.4259 | 2 | False | False | False | False |
| xgb_if | XGBoost + Isolation Forest | 99.7550 | 0.0885 | 99.8445 | 2 | True | False | False | True |
| rf_ae | Random Forest + Autoencoder | 99.5392 | 0.1043 | 99.4737 | 2 | False | False | False | False |

Sources: [final_model_selection.json](../../results/comparison/phase4/final_model_selection.json).

CSV retains original fractional rates; Markdown percentage columns are labeled explicitly.

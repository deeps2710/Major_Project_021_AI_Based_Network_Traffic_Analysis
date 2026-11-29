# Computational cost accounting

Reused component costs are not additional retraining. Individual timing: median of three warmed full-test scoring passes, excluding preprocessing/loading/I/O. Hybrid timing includes both component scorers and fusion; timing sessions differ.

| model | training time seconds | reused component training time seconds | fusion configuration time seconds | total component fit plus configuration seconds | inference time seconds | inference throughput records per second |
| --- | --- | --- | --- | --- | --- | --- |
| random_forest | 6.50202 | 0 | 0 | 6.50202 | 0.083567 | 478694 |
| xgboost | 5.84149 | 0 | 0 | 5.84149 | 0.0238019 | 1.68066e+06 |
| isolation_forest | 0.49474 | 0 | 0 | 0.49474 | 0.188585 | 212122 |
| autoencoder | 20.1316 | 0 | 0 | 20.1316 | 0.0758452 | 527430 |
| rf_if | 4.27696 | 6.99676 | 4.27696 | 11.2737 | 0.254445 | 157217 |
| xgb_if | 4.39488 | 6.33623 | 4.39488 | 10.7311 | 0.212087 | 188616 |
| rf_ae | 4.30763 | 26.6336 | 4.30763 | 30.9412 | 0.163091 | 245281 |

Sources: [model_comparison.csv](../../results/comparison/phase4/model_comparison.csv).

CSV retains original fractional rates; Markdown percentage columns are labeled explicitly.

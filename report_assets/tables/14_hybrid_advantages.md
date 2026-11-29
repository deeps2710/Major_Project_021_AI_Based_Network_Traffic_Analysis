# Measured hybrid changes against supervised baselines

Unlabeled fractional rates remain fractions unless the column explicitly states percent; changes are signed, not evidence of significance.

| hybrid | supervised baseline | standard recall change | standard f1 change | standard false negatives reduced | standard fpr change | standard inference ratio | unseen recall change | unseen fpr change |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| rf_if | random_forest | -0.00155372 | -6.58493e-05 | -13 | -0.000379315 | 3.0448 | -0.0002849 | -0.000474143 |
| xgb_if | xgboost | 0.000119517 | 0.000119396 | 1 | -3.16096e-05 | 8.91049 | 0.0169991 | 0.000126438 |
| rf_ae | random_forest | -0.000956137 | 0.000174396 | -8 | -0.000347705 | 1.95162 | -0.0002849 | -0.000410924 |

Sources: [hybrid_advantage_analysis.csv](../../results/comparison/phase4/hybrid_advantage_analysis.csv).

CSV retains original fractional rates; Markdown percentage columns are labeled explicitly.

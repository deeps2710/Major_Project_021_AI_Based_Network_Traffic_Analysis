# Held-out DDoS experiment

Unlabeled fractional rates remain fractions unless the column explicitly states percent; changes are signed, not evidence of significance.

| model | model display name | held out attack category | unseen attack records | unseen attacks detected | unseen attacks missed | unseen attack recall (%) | known attack records | known attacks detected | known attack recall (%) | overall precision (%) | overall recall (%) | overall f1 score (%) | false positive rate (%) | true positives | true negatives | false positives | false negatives | num test records | selected fusion |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| random_forest | Random Forest | DDoS | 10530 | 6702 | 3828 | 63.6467 | 6261 | 6244 | 99.7285 | 99.5923 | 77.1008 | 86.9151 | 0.1675 | 12946 | 31583 | 53 | 3845 | 48427 | individual |
| xgboost | XGBoost | DDoS | 10530 | 6441 | 4089 | 61.1681 | 6261 | 6241 | 99.6806 | 99.7326 | 75.5286 | 85.9593 | 0.1075 | 12682 | 31602 | 34 | 4109 | 48427 | individual |
| isolation_forest | Isolation Forest | DDoS | 10530 | 5296 | 5234 | 50.2944 | 6261 | 2942 | 46.9893 | 84.1213 | 49.0620 | 61.9771 | 4.9153 | 8238 | 30081 | 1555 | 8553 | 48427 | individual |
| autoencoder | Autoencoder | DDoS | 10530 | 6275 | 4255 | 59.5916 | 6261 | 3060 | 48.8740 | 92.1975 | 55.5953 | 69.3639 | 2.4972 | 9335 | 30846 | 790 | 7456 | 48427 | individual |
| rf_if | Random Forest + Isolation Forest | DDoS | 10530 | 6699 | 3831 | 63.6182 | 6261 | 6230 | 99.5049 | 99.7069 | 76.9996 | 86.8943 | 0.1201 | 12929 | 31598 | 38 | 3862 | 48427 | weighted_075 |
| xgb_if | XGBoost + Isolation Forest | DDoS | 10530 | 6620 | 3910 | 62.8680 | 6261 | 6244 | 99.7285 | 99.7055 | 76.6125 | 86.6467 | 0.1201 | 12864 | 31598 | 38 | 3927 | 48427 | weighted_075 |
| rf_ae | Random Forest + Autoencoder | DDoS | 10530 | 6699 | 3831 | 63.6182 | 6261 | 6233 | 99.5528 | 99.6916 | 77.0174 | 86.8998 | 0.1264 | 12932 | 31596 | 40 | 3859 | 48427 | weighted_075 |

Sources: [unseen_attack_comparison.csv](../../results/comparison/phase4/unseen_attack_comparison.csv).

CSV retains original fractional rates; Markdown percentage columns are labeled explicitly.

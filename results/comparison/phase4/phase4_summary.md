# Phase 4 executed results

## Standard test

| Model | Precision | Recall | F1 | FPR | Fusion |
| --- | --- | --- | --- | --- | --- |
| Random Forest | 99.36% | 99.82% | 99.59% | 0.17% | individual |
| XGBoost | 99.52% | 99.73% | 99.62% | 0.13% | individual |
| Isolation Forest | 67.81% | 50.78% | 58.07% | 6.38% | individual |
| Autoencoder | 72.99% | 54.52% | 62.42% | 5.34% | individual |
| Random Forest + Isolation Forest | 99.50% | 99.67% | 99.58% | 0.13% | weighted_075 |
| XGBoost + Isolation Forest | 99.53% | 99.74% | 99.64% | 0.12% | weighted_075 |
| Random Forest + Autoencoder | 99.49% | 99.73% | 99.61% | 0.14% | weighted_075 |

## Held-out DDoS test

| Model | Detected | Missed | DDoS recall | Known recall | Overall F1 | FPR |
| --- | --- | --- | --- | --- | --- | --- |
| Random Forest | 6702 | 3828 | 63.65% | 99.73% | 86.92% | 0.17% |
| XGBoost | 6441 | 4089 | 61.17% | 99.68% | 85.96% | 0.11% |
| Isolation Forest | 5296 | 5234 | 50.29% | 46.99% | 61.98% | 4.92% |
| Autoencoder | 6275 | 4255 | 59.59% | 48.87% | 69.36% | 2.50% |
| Random Forest + Isolation Forest | 6699 | 3831 | 63.62% | 99.50% | 86.89% | 0.12% |
| XGBoost + Isolation Forest | 6620 | 3910 | 62.87% | 99.73% | 86.65% | 0.12% |
| Random Forest + Autoencoder | 6699 | 3831 | 63.62% | 99.55% | 86.90% | 0.13% |

# Final model recommendation

Recommend **XGBoost + Isolation Forest** for the future offline dashboard.

Standard validation only: F1 descending, FPR ascending, recall descending; exact quality ties prefer fewer components as a compute-cost proxy, then fixed model ID. Test performance never changes the recommendation.
Selected standard-validation F1: **99.7550%**.
Measured full-test inference cost: **0.212087 s** for 40,003 records (preprocessing excluded).
The observed latency is reported for deployment planning and did not override validation selection.

- Best supervised by validation: **XGBoost**.
- Best unsupervised by validation: **Autoencoder**.
- Best hybrid by validation: **XGBoost + Isolation Forest**.
- Best observed held-out DDoS recall: **Random Forest**, 63.6467%, benign FPR 0.1675%.

The held-out ranking is descriptive independent experimental evidence, never a criterion for modifying the standard dashboard recommendation.
The three hybrid operating configurations were selected independently within each experiment using that experiment's validation records.
There is no dashboard implementation in Phase 4.


# Research findings

Four individual and three hybrid configurations completed in both experiments. The held-out category was DDoS, fixed in Phase 2; 10,530 held-out test records were evaluated.

Validation selected XGBoost + Isolation Forest for the future dashboard. Test scores did not modify this choice.

- Random Forest + Isolation Forest versus Random Forest: standard recall change -0.155 percentage points; F1 change -0.007 points; false negatives reduced -13; FPR change -0.038 points; measured inference ratio 3.04x. Held-out recall change -0.028 points and benign FPR change -0.047 points.
- XGBoost + Isolation Forest versus XGBoost: standard recall change +0.012 percentage points; F1 change +0.012 points; false negatives reduced +1; FPR change -0.003 points; measured inference ratio 8.91x. Held-out recall change +1.700 points and benign FPR change +0.013 points.
- Random Forest + Autoencoder versus Random Forest: standard recall change -0.096 percentage points; F1 change +0.017 points; false negatives reduced -8; FPR change -0.035 points; measured inference ratio 1.95x. Held-out recall change -0.028 points and benign FPR change -0.041 points.

These are measured differences at independently validation-selected operating points, not statistical significance or proof of robustness. All OR/AND/weighted candidates, including poorer ones, are retained. Higher recall can carry higher false-positive cost.

Limitations: one dataset, seed and fixed split; related-flow/day correlation can remain despite exact-duplicate separation; small rare-category support; sampling changes class proportions. Standard and held-out protocols share a source pool, so they are separate withholding experiments rather than independent external datasets. Anomaly thresholds use labels from validation. Timing reflects this machine and changing workload; standard component times were measured earlier than Phase 4 combined times. Held-out category evaluation does not prove real-world zero-day detection.

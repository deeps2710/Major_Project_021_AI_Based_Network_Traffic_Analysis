# Research findings

Four individual and three hybrid configurations completed in both experiments. The held-out category was DDoS, fixed in Phase 2; 10,530 held-out test records were evaluated.

Validation selected XGBoost + Isolation Forest for the future dashboard. Test scores did not modify this choice.

- Random Forest + Isolation Forest versus Random Forest: standard recall change -0.155 percentage points; F1 change -0.007 points; false negatives reduced -13; FPR change -0.038 points; measured inference ratio 3.04x. Held-out recall change -0.028 points and benign FPR change -0.047 points.
- XGBoost + Isolation Forest versus XGBoost: standard recall change +0.012 percentage points; F1 change +0.012 points; false negatives reduced +1; FPR change -0.003 points; measured inference ratio 8.91x. Held-out recall change +1.700 points and benign FPR change +0.013 points.
- Random Forest + Autoencoder versus Random Forest: standard recall change -0.096 percentage points; F1 change +0.017 points; false negatives reduced -8; FPR change -0.035 points; measured inference ratio 1.95x. Held-out recall change -0.028 points and benign FPR change -0.041 points.

These are measured differences at independently validation-selected operating points, not statistical significance or proof of robustness. All OR/AND/weighted candidates, including poorer ones, are retained. Higher recall can carry higher false-positive cost.

Limitations: one dataset, seed and fixed split; related-flow/day correlation can remain despite exact-duplicate separation; small rare-category support; sampling changes class proportions. Standard and held-out protocols share a source pool, so they are separate withholding experiments rather than independent external datasets. Anomaly thresholds use labels from validation. Timing reflects this machine and changing workload; standard component times were measured earlier than Phase 4 combined times. Held-out category evaluation does not prove real-world zero-day detection.

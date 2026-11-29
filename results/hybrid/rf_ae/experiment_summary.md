# Random Forest + Autoencoder: standard

Selected **weighted_075** by validation F1 (99.5392%), lower FPR, then higher recall.
Test precision 99.4873%; recall 99.7251%; F1 99.6061%; FPR 0.1359%.
Threshold 0.35; supervised weight 0.75.
All five configurations, including unfavorable results, are preserved in configurations/.
OR/AND retain individual thresholds. Their max/min normalized threshold-centered margins reproduce Boolean decisions exactly.
Weighted fusion uses validation-only 1st/99th percentile anomaly normalization, clipped to [0,1].
No test distribution determines normalization, weights, thresholds or fusion choice.

Reused component training: 26.633603s.
Incremental fusion configuration: 4.307630s. Actual combined inference: 0.163091s.
Median of 3 full-test serial component-score-plus-fusion passes after 1024-row warm-up, 4 CPU workers; excludes model loading, preprocessing, thresholding and I/O.
Other candidates report component-time-sum plus measured fusion-only estimates, explicitly distinguished from selected combined measurements.
The fit-record count denotes the available training partition; no additional detector is fitted by fusion.
The held-out experiment is category withholding, not proof of real-world zero-day detection.

# XGBoost + Isolation Forest: unseen_attack

Selected **weighted_075** by validation F1 (99.6566%), lower FPR, then higher recall.
Test precision 99.7055%; recall 76.6125%; F1 86.6467%; FPR 0.1201%.
Threshold 0.55; supervised weight 0.75.
All five configurations, including unfavorable results, are preserved in configurations/.
OR/AND retain individual thresholds. Their max/min normalized threshold-centered margins reproduce Boolean decisions exactly.
Weighted fusion uses validation-only 1st/99th percentile anomaly normalization, clipped to [0,1].
No test distribution determines normalization, weights, thresholds or fusion choice.

Reused component training: 11.145064s.
Incremental fusion configuration: 4.283426s. Actual combined inference: 0.227882s.
Median of 3 full-test serial component-score-plus-fusion passes after 1024-row warm-up, 4 CPU workers; excludes model loading, preprocessing, thresholding and I/O.
Other candidates report component-time-sum plus measured fusion-only estimates, explicitly distinguished from selected combined measurements.
The fit-record count denotes the available training partition; no additional detector is fitted by fusion.
The held-out experiment is category withholding, not proof of real-world zero-day detection.

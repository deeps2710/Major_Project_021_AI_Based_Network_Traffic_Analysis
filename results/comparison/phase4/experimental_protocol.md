# Phase 4 experimental protocol

Three combinations are evaluated: RF + IF (the original proposal), XGBoost + IF,
and RF + Autoencoder. No other primary configurations are introduced. Standard
experiments reuse the four completed Phase 3 fits and saved component predictions.

Each combination evaluates OR, AND, and weighted scores with supervised weights
0.25, 0.50 and 0.75. Each weighted score has its own small validation threshold
search, using the Phase 3 quantile/grid implementation. Configuration ranking is
validation F1 descending, FPR ascending, recall descending, then fixed ID.
The complete candidate set and selected configuration are frozen before hybrid
test scores are computed. Candidate test outcomes are reported without changing
that selection.

Anomaly normalization uses the validation score 1st and 99th percentiles:
`clip((score - q01) / max(q99-q01, 1e-12), 0, 1)`. Supervised probabilities are
unchanged in weighted fusion. OR/AND use unbounded threshold-centered margins,
each divided by its component's validation percentile range. Their continuous
score is the maximum/minimum margin, with decision boundary zero. No clipping
is applied to these margins, preserving decisions at exact threshold equality
and outside the validation score range. Unit tests and the full experiment audit
verify equality to Boolean OR/AND. ROC-AUC and AP always use continuous scores.

The Phase 2 DDoS protocol is fixed before Phase 4. Its independent split contains
113,682 training, 37,891 validation and 48,427 test rows, including 10,530 DDoS
records only in test. A fresh Phase 4 imputer, feature mask and scaler are fitted
on its training indices; verification confirms equality to the independently
prepared Phase 2 statistics and absence of cross-split exact-feature duplicates.
The original Phase 2 objects are preserved. Four new detectors are fitted in
RF, IF, XGBoost, AE order; IF and AE fit only 94,909 benign rows. All retain the
Phase 3 model-complexity protocol; class weighting is recalculated from the new
training population. Independent benign validation controls AE early stopping.
Newly fitted components are reused for this experiment's hybrids; its validation
calibration excludes DDoS. No standard model is transferred into this experiment.

Incremental hybrid training cost denotes normalization and validation configuration
search. Reused component training cost is recorded separately; it is not charged as
a new fit. Selected hybrid inference is actually measured as serial scoring of both
components plus fusion on identical full-test rows, with a 1,024-row warm-up and
three timing passes. Loading, preprocessing, thresholding and I/O are excluded.
Nonselected candidates report the sum of previously measured component latencies
plus their measured fusion-only latency, explicitly labeled as an estimate.
Machine workload differs across runs; latency ratios are descriptive measurements.

Final dashboard selection uses standard validation F1, then FPR, then recall.
Exact quality ties prefer fewer components as a simple compute-cost proxy, then
fixed ID. Actual latency is reported for deployment planning, without post-test
retuning. The separate highest held-out recall is descriptive test evidence and
cannot change the dashboard recommendation. The final XGB + IF margin over XGBoost
is small: one fewer validation false positive and identical validation recall.
This is not a significance claim or proof of general robustness.

All experiments preserve metrics, thresholds, hyperparameters, per-record scores,
logs, numerical curve tables and 300-DPI images. Full prediction files and large
models remain locally Git-ignored; completion manifests retain their byte hashes.
Phase 3 evidence is not overwritten. Research figures can be recreated from compact
tables with `python -m scripts.regenerate_phase4_figures` without model loading,
dataset access or fitting. Logs can be redisplayed with PowerShell `Get-Content`.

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

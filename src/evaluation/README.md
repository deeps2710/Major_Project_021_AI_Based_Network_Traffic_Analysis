# Evaluation implementation scope

Subsequent work must compare all seven configurations on common held-out splits,
optimize thresholds on validation data, and evaluate attack categories excluded from
training and tuning. Keep original attack-category labels and source provenance.
`dataset_eda.py` creates the six Phase 2 dataset figures and their numerical source
tables. It does not train, score or compare detector models. Detector evaluation
remains subsequent-phase work.

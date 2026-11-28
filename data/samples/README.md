# Offline dashboard fixture

`dashboard_sample.csv` is a small input-only CSV drawn reproducibly from the standard
test split, with one available representative per attack category followed by a seeded
sample, up to 200 records total. It uses the candidate input feature schema; the saved
preprocessor performs training-derived feature selection and imputation.

The separate `dashboard_sample_manifest.json` records source IDs and labels for review.
Labels and metadata do not appear in the input CSV. This fixture supports later upload
and inference checks, not model tuning or a representative performance estimate.

# Dataset availability inventory

Observed on 28 November 2026. At that time no raw datasets were tracked. The eight
verified copies were later added under `data/raw/` through Git LFS at the user's request.
The selected external source is `%USERPROFILE%\Downloads\MachineLearningCSV\MachineLearningCVE`,
referenced by ignored `config/local.json`. It contains all eight CSVs documented by
the original repository as CICIDS2017. These are locally observed copies; their hashes
were not compared with publisher checksums.

| File | Bytes | Header columns | Label column |
| --- | ---: | ---: | --- |
| Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv | 77,123,859 | 79 | Present |
| Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv | 76,906,168 | 79 | Present |
| Friday-WorkingHours-Morning.pcap_ISCX.csv | 58,316,725 | 79 | Present |
| Monday-WorkingHours.pcap_ISCX.csv | 176,927,918 | 79 | Present |
| Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv | 83,102,436 | 79 | Present |
| Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv | 52,023,263 | 79 | Present |
| Tuesday-WorkingHours.pcap_ISCX.csv | 135,078,995 | 79 | Present |
| Wednesday-workingHours.pcap_ISCX.csv | 225,166,395 | 79 | Present |
| **Total** | **884,645,759** | | |

Full-file SHA-256 values, normalized headers, repeated column names and five-row label
previews are in `results/dataset/availability.json`. The inventory reads in bounded
memory; it is not EDA and does not claim full row counts or attack-category coverage.
No datasets were duplicated or relocated. The historical training source's sample cap
is not the actual raw dataset size.

## Other local evidence (untouched)

A scoped search of Downloads, Documents and the adjacent `IF-LOF Hybrid Unsupervised Model`
workspace also found:

- Another directory containing the same eight filenames beneath
  `%USERPROFILE%\Downloads\NetSentinel_Person3_Starter (2)\NetSentinel_Person3_Starter`.
  It was not selected or deduplicated; filenames alone do not prove identical contents.
- `network_traffic_analysis.csv` and `analysis_results.csv` in Downloads, plus
  `terminal_hybrid_results.csv` beneath the starter project. These were not selected
  as raw benchmark inputs; their provenance was not established.
- Historical result CSVs in the neighboring IF-LOF workspace. That is a separate
  checkout and was not changed or imported into this repository.
- Unrelated `Exp 5` through `Exp 10` notebooks in Downloads. No notebooks occur in
  the requested repository's checked-out tree; external notebooks were not imported.

The search was scoped, not a whole-disk audit. No UNSW-NB15 or NSL-KDD files were found
in that search. No processed datasets or demonstration samples were present in this
checkout. Preserve original attack categories and verify encodings, duplicate headers,
full class distributions and split leakage in the next phase.

## Phase 2 full inspection update

The Phase 1 five-row availability inspection above is now supplemented by a full scan:
**2,830,743 records**, **2,273,097 BENIGN**, and
**557,646 ATTACK**, across 14 attack categories plus BENIGN.
Files and raw hashes are unchanged. Original labels, per-file counts, missing/invalid
values, duplicate statistics and feature names are in `results/dataset/dataset_summary.json`.
The full original, cleaned and sampled category distributions are recorded separately
in `results/dataset/dataset_distribution.csv`; original unmodified label strings are
counted in `original_label_distribution.csv`.

The sampled pool has 200,000 records. It is stored once locally under
`data/processed/phase2/`, with separate standard/unseen row-index manifests. The compact
dashboard CSV is in `data/samples/`. No raw CSVs were copied or altered.

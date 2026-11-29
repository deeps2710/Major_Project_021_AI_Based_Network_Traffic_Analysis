# Experimental split sizes

Held-out DDoS occurs only in the held-out test split. Standard and held-out protocols share a source pool.

| experiment | split | records |
| --- | --- | --- |
| standard | train | 120000 |
| standard | validation | 39997 |
| standard | test | 40003 |
| unseen_attack | train | 113682 |
| unseen_attack | validation | 37891 |
| unseen_attack | test | 48427 |

Sources: [split_summary.csv](../../results/dataset/split_summary.csv).

CSV retains original fractional rates; Markdown percentage columns are labeled explicitly.

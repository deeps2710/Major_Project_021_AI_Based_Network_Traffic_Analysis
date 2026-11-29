# Data cleaning accounting



| scope | step | records before | records removed | records after | records modified |
| --- | --- | --- | --- | --- | --- |
| full_dataset | raw_input | 2830743 | 0 | 2830743 | 0 |
| full_dataset | normalize_columns_and_labels | 2830743 | 0 | 2830743 | 2180 |
| full_dataset | numeric_conversion_missing_infinite_to_nan | 2830743 | 0 | 2830743 | 2867 |
| full_dataset | invalid_label_removal | 2830743 | 0 | 2830743 | 0 |
| full_dataset | conflicting_category_groups_removed | 2830743 | 7020 | 2823723 | 0 |
| full_dataset | nonconflicting_duplicates_removed | 2823723 | 302757 | 2520966 | 0 |
| full_dataset | category_aware_sampling_not_selected | 2520966 | 2320966 | 200000 | 0 |
| standard/train | after_train_fitted_feature_removal_and_imputation_duplicate_pruning | 120000 | 0 | 120000 | 66 |
| standard/validation | after_train_fitted_feature_removal_and_imputation_duplicate_pruning | 39997 | 0 | 39997 | 26 |
| standard/test | after_train_fitted_feature_removal_and_imputation_duplicate_pruning | 40003 | 0 | 40003 | 27 |
| unseen_attack/train | after_train_fitted_feature_removal_and_imputation_duplicate_pruning | 113682 | 0 | 113682 | 69 |
| unseen_attack/validation | after_train_fitted_feature_removal_and_imputation_duplicate_pruning | 37891 | 0 | 37891 | 24 |
| unseen_attack/test | after_train_fitted_feature_removal_and_imputation_duplicate_pruning | 48427 | 0 | 48427 | 26 |

Sources: [data_cleaning_summary.csv](../../results/dataset/data_cleaning_summary.csv).

CSV retains original fractional rates; Markdown percentage columns are labeled explicitly.

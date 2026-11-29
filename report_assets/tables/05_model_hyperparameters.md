# Executed model and hybrid configurations

Parameters describe saved fits/configurations; nested normalization values are JSON.

| experiment | model | parameter | value |
| --- | --- | --- | --- |
| standard | random_forest | random_state | 42 |
| standard | random_forest | cpu_workers | 4 |
| standard | random_forest | input_features | 69 |
| standard | random_forest | n_estimators | 120 |
| standard | random_forest | max_depth | 20 |
| standard | random_forest | min_samples_leaf | 2 |
| standard | random_forest | max_features | "sqrt" |
| standard | random_forest | class_weight | "balanced_subsample" |
| standard | random_forest | max_samples | 0.8 |
| standard | random_forest | bootstrap | true |
| standard | random_forest | training_population | "all labeled standard training records" |
| standard | isolation_forest | random_state | 42 |
| standard | isolation_forest | cpu_workers | 4 |
| standard | isolation_forest | input_features | 69 |
| standard | isolation_forest | n_estimators | 100 |
| standard | isolation_forest | max_samples | 1024 |
| standard | isolation_forest | contamination | "auto" |
| standard | isolation_forest | max_features | 1.0 |
| standard | isolation_forest | bootstrap | false |
| standard | isolation_forest | training_population | "benign training records only" |
| standard | isolation_forest | score_definition | "negative score_samples; higher means more suspicious" |
| standard | xgboost | random_state | 42 |
| standard | xgboost | cpu_workers | 4 |
| standard | xgboost | input_features | 69 |
| standard | xgboost | n_estimators | 160 |
| standard | xgboost | max_depth | 5 |
| standard | xgboost | learning_rate | 0.08 |
| standard | xgboost | min_child_weight | 3 |
| standard | xgboost | subsample | 0.8 |
| standard | xgboost | colsample_bytree | 0.8 |
| standard | xgboost | reg_lambda | 1.0 |
| standard | xgboost | objective | "binary:logistic" |
| standard | xgboost | tree_method | "hist" |
| standard | xgboost | device | "cpu" |
| standard | xgboost | eval_metric | "logloss" |
| standard | xgboost | early_stopping_rounds | 15 |
| standard | xgboost | scale_pos_weight | 3.7825913674225817 |
| standard | xgboost | training_population | "all labeled standard training records" |
| standard | autoencoder | random_state | 42 |
| standard | autoencoder | cpu_workers | 4 |
| standard | autoencoder | input_features | 69 |
| standard | autoencoder | architecture | [69, 64, 32, 16, 32, 64, 69] |
| standard | autoencoder | hidden_activation | "relu" |
| standard | autoencoder | output_activation | "identity" |
| standard | autoencoder | solver | "adam" |
| standard | autoencoder | batch_size | 256 |
| standard | autoencoder | learning_rate_init | 0.001 |
| standard | autoencoder | alpha | 0.0001 |
| standard | autoencoder | max_epochs | 20 |
| standard | autoencoder | patience | 3 |
| standard | autoencoder | min_delta | 1e-05 |
| standard | autoencoder | early_stopping | "independent standard benign validation records" |
| standard | autoencoder | training_population | "benign training records only" |
| standard | autoencoder | loss_reporting | "plain mean squared reconstruction error across records and features" |
| standard | autoencoder | sklearn_internal_objective | "half squared error plus L2 regularization" |
| standard | autoencoder | scaling | "saved Phase 2 standard training-fitted StandardScaler; no refitting or clipping" |
| standard | rf_if | normalization | {"fitted_on": "validation scores only", "quantiles": [0.01, 0.99], "supervised": {"lower": 0.0, "scale": 1.0}, "anomaly": {"lower": 0.31365909787098617, "scale": 0.3487760151720602}, "weighted_normalization": "clip((anomaly-lower)/scale, 0, 1); supervised probability unchanged", "rule_margin": "(score-component_threshold)/validation_1st_to_99th_percentile_range; no clipping"} |
| standard | rf_if | supervised_threshold | 0.35 |
| standard | rf_if | anomaly_threshold | 0.47561700352905595 |
| standard | rf_if | configuration_id | "weighted_075" |
| standard | rf_if | strategy | "weighted" |
| standard | rf_if | supervised_weight | 0.75 |
| standard | rf_if | anomaly_weight | 0.25 |
| standard | rf_if | selected_threshold | 0.39999999999999997 |
| standard | xgb_if | normalization | {"fitted_on": "validation scores only", "quantiles": [0.01, 0.99], "supervised": {"lower": 3.6626195651479065e-05, "scale": 0.9999323793890653}, "anomaly": {"lower": 0.31365909787098617, "scale": 0.3487760151720602}, "weighted_normalization": "clip((anomaly-lower)/scale, 0, 1); supervised probability unchanged", "rule_margin": "(score-component_threshold)/validation_1st_to_99th_percentile_range; no clipping"} |
| standard | xgb_if | supervised_threshold | 0.7 |
| standard | xgb_if | anomaly_threshold | 0.47561700352905595 |
| standard | xgb_if | configuration_id | "weighted_075" |
| standard | xgb_if | strategy | "weighted" |
| standard | xgb_if | supervised_weight | 0.75 |
| standard | xgb_if | anomaly_weight | 0.25 |
| standard | xgb_if | selected_threshold | 0.5499999999999999 |
| standard | rf_ae | normalization | {"fitted_on": "validation scores only", "quantiles": [0.01, 0.99], "supervised": {"lower": 0.0, "scale": 1.0}, "anomaly": {"lower": 0.0002240327032995533, "scale": 1.9756458689537}, "weighted_normalization": "clip((anomaly-lower)/scale, 0, 1); supervised probability unchanged", "rule_margin": "(score-component_threshold)/validation_1st_to_99th_percentile_range; no clipping"} |
| standard | rf_ae | supervised_threshold | 0.35 |
| standard | rf_ae | anomaly_threshold | 0.05916343928661262 |
| standard | rf_ae | configuration_id | "weighted_075" |
| standard | rf_ae | strategy | "weighted" |
| standard | rf_ae | supervised_weight | 0.75 |
| standard | rf_ae | anomaly_weight | 0.25 |
| standard | rf_ae | selected_threshold | 0.35 |
| unseen_attack | random_forest | random_state | 42 |
| unseen_attack | random_forest | cpu_workers | 4 |
| unseen_attack | random_forest | input_features | 69 |
| unseen_attack | random_forest | n_estimators | 120 |
| unseen_attack | random_forest | max_depth | 20 |
| unseen_attack | random_forest | min_samples_leaf | 2 |
| unseen_attack | random_forest | max_features | "sqrt" |
| unseen_attack | random_forest | class_weight | "balanced_subsample" |
| unseen_attack | random_forest | max_samples | 0.8 |
| unseen_attack | random_forest | bootstrap | true |
| unseen_attack | random_forest | training_population | "all labeled unseen_attack training records" |
| unseen_attack | isolation_forest | random_state | 42 |
| unseen_attack | isolation_forest | cpu_workers | 4 |
| unseen_attack | isolation_forest | input_features | 69 |
| unseen_attack | isolation_forest | n_estimators | 100 |
| unseen_attack | isolation_forest | max_samples | 1024 |
| unseen_attack | isolation_forest | contamination | "auto" |
| unseen_attack | isolation_forest | max_features | 1.0 |
| unseen_attack | isolation_forest | bootstrap | false |
| unseen_attack | isolation_forest | training_population | "benign training records only" |
| unseen_attack | isolation_forest | score_definition | "negative score_samples; higher means more suspicious" |
| unseen_attack | xgboost | random_state | 42 |
| unseen_attack | xgboost | cpu_workers | 4 |
| unseen_attack | xgboost | input_features | 69 |
| unseen_attack | xgboost | n_estimators | 160 |
| unseen_attack | xgboost | max_depth | 5 |
| unseen_attack | xgboost | learning_rate | 0.08 |
| unseen_attack | xgboost | min_child_weight | 3 |
| unseen_attack | xgboost | subsample | 0.8 |
| unseen_attack | xgboost | colsample_bytree | 0.8 |
| unseen_attack | xgboost | reg_lambda | 1.0 |
| unseen_attack | xgboost | objective | "binary:logistic" |
| unseen_attack | xgboost | tree_method | "hist" |
| unseen_attack | xgboost | device | "cpu" |
| unseen_attack | xgboost | eval_metric | "logloss" |
| unseen_attack | xgboost | early_stopping_rounds | 15 |
| unseen_attack | xgboost | scale_pos_weight | 5.055611782879668 |
| unseen_attack | xgboost | training_population | "all labeled unseen_attack training records" |
| unseen_attack | autoencoder | random_state | 42 |
| unseen_attack | autoencoder | cpu_workers | 4 |
| unseen_attack | autoencoder | input_features | 69 |
| unseen_attack | autoencoder | architecture | [69, 64, 32, 16, 32, 64, 69] |
| unseen_attack | autoencoder | hidden_activation | "relu" |
| unseen_attack | autoencoder | output_activation | "identity" |
| unseen_attack | autoencoder | solver | "adam" |
| unseen_attack | autoencoder | batch_size | 256 |
| unseen_attack | autoencoder | learning_rate_init | 0.001 |
| unseen_attack | autoencoder | alpha | 0.0001 |
| unseen_attack | autoencoder | max_epochs | 20 |
| unseen_attack | autoencoder | patience | 3 |
| unseen_attack | autoencoder | min_delta | 1e-05 |
| unseen_attack | autoencoder | early_stopping | "independent unseen_attack benign validation records" |
| unseen_attack | autoencoder | training_population | "benign training records only" |
| unseen_attack | autoencoder | loss_reporting | "plain mean squared reconstruction error across records and features" |
| unseen_attack | autoencoder | sklearn_internal_objective | "half squared error plus L2 regularization" |
| unseen_attack | autoencoder | scaling | "saved Phase 2 unseen_attack training-fitted StandardScaler; no refitting or clipping" |
| unseen_attack | rf_if | normalization | {"fitted_on": "validation scores only", "quantiles": [0.01, 0.99], "supervised": {"lower": 0.0, "scale": 1.0}, "anomaly": {"lower": 0.31365909787098617, "scale": 0.34761336525925585}, "weighted_normalization": "clip((anomaly-lower)/scale, 0, 1); supervised probability unchanged", "rule_margin": "(score-component_threshold)/validation_1st_to_99th_percentile_range; no clipping"} |
| unseen_attack | rf_if | supervised_threshold | 0.35 |
| unseen_attack | rf_if | anomaly_threshold | 0.49286023508631965 |
| unseen_attack | rf_if | configuration_id | "weighted_075" |
| unseen_attack | rf_if | strategy | "weighted" |
| unseen_attack | rf_if | supervised_weight | 0.75 |
| unseen_attack | rf_if | anomaly_weight | 0.25 |
| unseen_attack | rf_if | selected_threshold | 0.39999999999999997 |
| unseen_attack | xgb_if | normalization | {"fitted_on": "validation scores only", "quantiles": [0.01, 0.99], "supervised": {"lower": 2.5261827795475258e-05, "scale": 0.9999413595711303}, "anomaly": {"lower": 0.31365909787098617, "scale": 0.34761336525925585}, "weighted_normalization": "clip((anomaly-lower)/scale, 0, 1); supervised probability unchanged", "rule_margin": "(score-component_threshold)/validation_1st_to_99th_percentile_range; no clipping"} |
| unseen_attack | xgb_if | supervised_threshold | 0.75 |
| unseen_attack | xgb_if | anomaly_threshold | 0.49286023508631965 |
| unseen_attack | xgb_if | configuration_id | "weighted_075" |
| unseen_attack | xgb_if | strategy | "weighted" |
| unseen_attack | xgb_if | supervised_weight | 0.75 |
| unseen_attack | xgb_if | anomaly_weight | 0.25 |
| unseen_attack | xgb_if | selected_threshold | 0.5499999999999999 |
| unseen_attack | rf_ae | normalization | {"fitted_on": "validation scores only", "quantiles": [0.01, 0.99], "supervised": {"lower": 0.0, "scale": 1.0}, "anomaly": {"lower": 0.0003644205065077048, "scale": 1.6896326583628762}, "weighted_normalization": "clip((anomaly-lower)/scale, 0, 1); supervised probability unchanged", "rule_margin": "(score-component_threshold)/validation_1st_to_99th_percentile_range; no clipping"} |
| unseen_attack | rf_ae | supervised_threshold | 0.35 |
| unseen_attack | rf_ae | anomaly_threshold | 0.12264425375890146 |
| unseen_attack | rf_ae | configuration_id | "weighted_075" |
| unseen_attack | rf_ae | strategy | "weighted" |
| unseen_attack | rf_ae | supervised_weight | 0.75 |
| unseen_attack | rf_ae | anomaly_weight | 0.25 |
| unseen_attack | rf_ae | selected_threshold | 0.35 |

Sources: [hyperparameters.json](../../results/individual/random_forest/hyperparameters.json), [hyperparameters.json](../../results/individual/isolation_forest/hyperparameters.json), [hyperparameters.json](../../results/individual/xgboost/hyperparameters.json), [hyperparameters.json](../../results/individual/autoencoder/hyperparameters.json), [hyperparameters.json](../../results/hybrid/rf_if/hyperparameters.json), [hyperparameters.json](../../results/hybrid/xgb_if/hyperparameters.json), [hyperparameters.json](../../results/hybrid/rf_ae/hyperparameters.json), [hyperparameters.json](../../results/unseen_attack/individual/random_forest/hyperparameters.json), [hyperparameters.json](../../results/unseen_attack/individual/isolation_forest/hyperparameters.json), [hyperparameters.json](../../results/unseen_attack/individual/xgboost/hyperparameters.json), [hyperparameters.json](../../results/unseen_attack/individual/autoencoder/hyperparameters.json), [hyperparameters.json](../../results/unseen_attack/hybrid/rf_if/hyperparameters.json), [hyperparameters.json](../../results/unseen_attack/hybrid/xgb_if/hyperparameters.json), [hyperparameters.json](../../results/unseen_attack/hybrid/rf_ae/hyperparameters.json).

CSV retains original fractional rates; Markdown percentage columns are labeled explicitly.

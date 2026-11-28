"""Exactly four individual detector configurations; no hybrid implementation."""

import numpy as np
from sklearn.ensemble import IsolationForest, RandomForestClassifier

from src.models.autoencoder import reconstruction_error

MODELS = ("random_forest", "isolation_forest", "xgboost", "autoencoder")
DISPLAY = {"random_forest": "Random Forest", "isolation_forest": "Isolation Forest",
           "xgboost": "XGBoost", "autoencoder": "Autoencoder"}


def configuration(name, training_labels, workers=4):
    base = {"random_state": 42, "cpu_workers": workers, "input_features": 69}
    if name == "random_forest":
        return {**base, "n_estimators": 120, "max_depth": 20, "min_samples_leaf": 2,
                "max_features": "sqrt", "class_weight": "balanced_subsample", "max_samples": .8,
                "bootstrap": True, "training_population": "all labeled standard training records"}
    if name == "isolation_forest":
        return {**base, "n_estimators": 100, "max_samples": 1024, "contamination": "auto",
                "max_features": 1.0, "bootstrap": False, "training_population": "benign training records only",
                "score_definition": "negative score_samples; higher means more suspicious"}
    if name == "xgboost":
        negative, positive = np.bincount(training_labels, minlength=2)
        return {**base, "n_estimators": 160, "max_depth": 5, "learning_rate": .08,
                "min_child_weight": 3, "subsample": .8, "colsample_bytree": .8,
                "reg_lambda": 1.0, "objective": "binary:logistic", "tree_method": "hist",
                "device": "cpu", "eval_metric": "logloss", "early_stopping_rounds": 15,
                "scale_pos_weight": float(negative / positive),
                "training_population": "all labeled standard training records"}
    if name == "autoencoder":
        return {**base, "architecture": [69, 64, 32, 16, 32, 64, 69],
                "hidden_activation": "relu", "output_activation": "identity", "solver": "adam",
                "batch_size": 256, "learning_rate_init": .001, "alpha": .0001,
                "max_epochs": 20, "patience": 3, "min_delta": .00001,
                "early_stopping": "independent standard benign validation records",
                "training_population": "benign training records only",
                "loss_reporting": "plain mean squared reconstruction error across records and features",
                "sklearn_internal_objective": "half squared error plus L2 regularization",
                "scaling": "saved Phase 2 standard training-fitted StandardScaler; no refitting or clipping"}
    raise ValueError(f"Unsupported model: {name}")


def build_model(name, parameters):
    shared = {k: v for k, v in parameters.items() if k not in
              {"cpu_workers", "input_features", "training_population", "score_definition"}}
    shared["n_jobs"] = parameters["cpu_workers"]
    if name == "random_forest":
        return RandomForestClassifier(**shared)
    if name == "isolation_forest":
        return IsolationForest(**shared)
    if name == "xgboost":
        from xgboost import XGBClassifier
        return XGBClassifier(**shared)
    raise ValueError("Autoencoder uses its explicit epoch/checkpoint training function")


def threat_scores(name, model, features):
    if name in ("random_forest", "xgboost"):
        attack_index = int(np.flatnonzero(model.classes_ == 1)[0])
        return np.asarray(model.predict_proba(features)[:, attack_index], dtype=np.float64)
    if name == "isolation_forest":
        return -model.score_samples(features)
    if name == "autoencoder":
        return reconstruction_error(model, features)
    raise ValueError(name)

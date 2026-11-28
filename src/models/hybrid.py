"""Validation-calibrated OR, AND and weighted continuous-score fusion."""
import numpy as np

HYBRIDS = {"rf_if": ("random_forest", "isolation_forest"),
           "xgb_if": ("xgboost", "isolation_forest"),
           "rf_ae": ("random_forest", "autoencoder")}
DISPLAY = {"rf_if": "Random Forest + Isolation Forest", "xgb_if": "XGBoost + Isolation Forest",
           "rf_ae": "Random Forest + Autoencoder"}


def fit_normalization(supervised_validation, anomaly_validation):
    def bounds(values):
        lower, upper = np.quantile(values, [.01, .99])
        return {"lower": float(lower), "scale": float(max(upper - lower, 1e-12))}
    return {"fitted_on": "validation scores only", "quantiles": [.01, .99],
            "supervised": bounds(supervised_validation), "anomaly": bounds(anomaly_validation),
            "weighted_normalization": "clip((anomaly-lower)/scale, 0, 1); supervised probability unchanged",
            "rule_margin": "(score-component_threshold)/validation_1st_to_99th_percentile_range; no clipping"}


def fusion_score(supervised_scores, anomaly_scores, configuration):
    p = np.asarray(supervised_scores, dtype=np.float64)
    a = np.asarray(anomaly_scores, dtype=np.float64)
    norm = configuration["normalization"]
    strategy = configuration["strategy"]
    if strategy == "weighted":
        anomaly = np.clip((a - norm["anomaly"]["lower"]) / norm["anomaly"]["scale"], 0, 1)
        weight = configuration["supervised_weight"]
        return weight * p + (1 - weight) * anomaly
    ps = (p - configuration["supervised_threshold"]) / norm["supervised"]["scale"]
    ans = (a - configuration["anomaly_threshold"]) / norm["anomaly"]["scale"]
    if strategy == "or":
        return np.maximum(ps, ans)
    if strategy == "and":
        return np.minimum(ps, ans)
    raise ValueError(strategy)


def assert_rule_equivalence(p, a, configuration, scores):
    strategy = configuration["strategy"]
    if strategy in ("or", "and"):
        left = np.asarray(p) >= configuration["supervised_threshold"]
        right = np.asarray(a) >= configuration["anomaly_threshold"]
        expected = left | right if strategy == "or" else left & right
        if not np.array_equal(scores >= 0, expected):
            raise AssertionError("Continuous hybrid score does not reproduce its Boolean rule")

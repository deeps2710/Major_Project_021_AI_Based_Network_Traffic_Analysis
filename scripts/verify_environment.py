"""Verify required imports and versions without fitting any estimator."""

import importlib
import importlib.metadata
import json
import platform
import sys


def main():
    packages = {
        "numpy": "numpy", "pandas": "pandas", "scikit-learn": "sklearn",
        "xgboost": "xgboost", "matplotlib": "matplotlib",
        "streamlit": "streamlit", "joblib": "joblib",
    }
    report = {"python": platform.python_version(), "platform": platform.platform(), "packages": {}}
    errors = {}
    for distribution, module in packages.items():
        try:
            importlib.import_module(module)
            report["packages"][distribution] = importlib.metadata.version(distribution)
        except Exception as exc:
            errors[distribution] = str(exc)
    if "scikit-learn" not in errors:
        from sklearn.ensemble import IsolationForest, RandomForestClassifier
        from sklearn.neural_network import MLPRegressor

        # Construction only: no training, prediction, or dataset access.
        RandomForestClassifier(n_jobs=1, random_state=42)
        IsolationForest(n_jobs=1, random_state=42)
        MLPRegressor(hidden_layer_sizes=(32, 8, 32), random_state=42)
    if "xgboost" not in errors:
        from xgboost import XGBClassifier

        XGBClassifier(device="cpu", n_jobs=1, random_state=42)
    report["errors"] = errors
    report["ready"] = not errors and sys.version_info >= (3, 12)
    report["training_performed"] = False
    print(json.dumps(report, indent=2))
    return 0 if report["ready"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

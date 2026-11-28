"""Retained Random Forest baseline; Phase 1 does not execute training.

Future invocation from the repository: python -m src.models.random_forest
Outputs are separated from the preserved historical model and metrics.
"""

import json
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    accuracy_score, classification_report, confusion_matrix, f1_score,
    precision_score, recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from src.paths import ROOT
from src.preprocessing.cicids2017 import RANDOM_STATE, load_dataset

MODEL_DIR = ROOT / "models" / "random_forest"
REPORT_DIR = ROOT / "results" / "individual" / "random_forest"


def main():
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    X, y = load_dataset()

    # Stratification helps preserve the class ratio in both sets.
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=RANDOM_STATE,
        stratify=y,
    )

    model = Pipeline([
        (
            "imputer",
            SimpleImputer(strategy="median", keep_empty_features=True),
        ),
        (
            "classifier",
            RandomForestClassifier(
                n_estimators=150,
                max_depth=20,
                min_samples_leaf=2,
                class_weight="balanced",
                n_jobs=-1,
                random_state=RANDOM_STATE,
            ),
        ),
    ])

    print("\nTraining Random Forest...")
    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    report = classification_report(
        y_test,
        predictions,
        labels=[0, 1],
        target_names=["BENIGN", "ATTACK"],
        output_dict=True,
        zero_division=0,
    )

    print("\nEvaluation results")
    print(classification_report(
        y_test,
        predictions,
        labels=[0, 1],
        target_names=["BENIGN", "ATTACK"],
        zero_division=0,
    ))
    print("Confusion matrix:")
    print(confusion_matrix(y_test, predictions, labels=[0, 1]))

    metrics = {
        "accuracy": float(accuracy_score(y_test, predictions)),
        "precision_attack": float(
            precision_score(y_test, predictions, zero_division=0)
        ),
        "recall_attack": float(
            recall_score(y_test, predictions, zero_division=0)
        ),
        "f1_attack": float(
            f1_score(y_test, predictions, zero_division=0)
        ),
        "confusion_matrix": confusion_matrix(
            y_test, predictions, labels=[0, 1]
        ).tolist(),
        "classification_report": report,
        "training_rows": int(len(X_train)),
        "testing_rows": int(len(X_test)),
        "features": list(X.columns),
    }

    joblib.dump(
        {
            "model": model,
            "features": list(X.columns),
            "classes": {0: "BENIGN", 1: "ATTACK"},
        },
        MODEL_DIR / "traffic_model.joblib",
    )

    with open(REPORT_DIR / "metrics.json", "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    print("\nModel saved to models/random_forest/traffic_model.joblib")
    print("Metrics saved to results/individual/random_forest/metrics.json")


if __name__ == "__main__":
    main()

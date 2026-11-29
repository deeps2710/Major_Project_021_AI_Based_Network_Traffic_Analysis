"""Real-artifact pipeline parity and Streamlit interaction tests; no training."""
import io
import json
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd
from streamlit.testing.v1 import AppTest

from src.paths import ROOT
from src.inference import (MODELS, InputError, ArtifactError, load_detector, validate_csv,
                           predict, prediction_csv, result_dir, require_file)

SAMPLE = ROOT / "data/samples/dashboard_sample.csv"
FEATURES = json.loads((ROOT / "results/dataset/standard_feature_schema.json").read_text())["input_features"]


class CSVValidationTests(unittest.TestCase):
    def setUp(self):
        self.frame = pd.read_csv(SAMPLE).head(5)

    def parse(self, frame):
        return validate_csv(frame.to_csv(index=False).encode(), FEATURES)

    def test_order_extra_columns_and_labels(self):
        frame = self.frame[list(reversed(FEATURES))].copy()
        frame["Label"] = ["BENIGN", "DDoS", "PortScan", "Bot", "Infiltration"]
        frame["note"] = "untouched"
        valid = self.parse(frame)
        np.testing.assert_allclose(valid.values, self.frame.to_numpy(), equal_nan=True)
        self.assertEqual(valid.labels.tolist(), [0, 1, 1, 1, 1])
        self.assertEqual(valid.frame.note.iloc[0], "untouched")

    def test_missing_infinite_and_invalid(self):
        frame = self.frame.copy().astype(float)
        frame.iloc[0, 0], frame.iloc[1, 0] = np.nan, np.inf
        valid = self.parse(frame)
        self.assertTrue(np.isnan(valid.values[:2, 0]).all())
        self.assertTrue(any("infinite" in note for note in valid.notes))
        frame[FEATURES[0]] = frame[FEATURES[0]].astype(str)
        frame.loc[0, FEATURES[0]] = "not numeric"
        with self.assertRaisesRegex(InputError, "Nonnumeric"):
            self.parse(frame)

    def test_schema_and_resource_limits(self):
        with self.assertRaisesRegex(InputError, "Missing required"):
            self.parse(self.frame.drop(columns=FEATURES[:2]))
        content = self.frame.to_csv(index=False).encode()
        with patch("src.inference.MAX_BYTES", 10), self.assertRaises(InputError):
            validate_csv(content, FEATURES)
        with patch("src.inference.MAX_ROWS", 2), self.assertRaisesRegex(InputError, "data records"):
            validate_csv(content, FEATURES)
        with self.assertRaisesRegex(InputError, "unique"):
            validate_csv(b"a,a\n1,2\n", FEATURES)
        with self.assertRaises(InputError):
            validate_csv(b"\xff\x00", FEATURES)
        with self.assertRaisesRegex(InputError, "no data"):
            validate_csv((",".join(FEATURES) + "\n").encode(), FEATURES)
        with self.assertRaisesRegex(InputError, "fields"):
            validate_csv((",".join(FEATURES) + "\n1,2\n").encode(), FEATURES)

    def test_label_absence_unknown_and_conflict(self):
        self.assertIsNone(self.parse(self.frame).labels)
        self.frame["Label"] = "unknown"
        self.assertIsNone(self.parse(self.frame).labels)
        self.frame["Label"] = "BENIGN"
        self.frame["binary_label"] = 1
        self.assertIsNone(self.parse(self.frame).labels)

    def test_missing_artifact_message(self):
        with self.assertRaisesRegex(ArtifactError, "never trains replacements"):
            require_file(ROOT / "models/does-not-exist-phase5.joblib")


class SavedPredictionParityTests(unittest.TestCase):
    def test_all_seven_match_saved_predictions(self):
        valid = validate_csv(SAMPLE.read_bytes(), FEATURES)
        records = json.loads(SAMPLE.with_name("dashboard_sample_manifest.json").read_text())["records"]
        ids = [r["record_id"] for r in records]
        for name in MODELS:
            with self.subTest(model=name):
                detector = load_detector(name)
                output, metrics, elapsed = predict(valid, detector)
                expected = pd.read_csv(result_dir(name) / "test_predictions.csv").set_index("record_id").loc[ids]
                np.testing.assert_allclose(output.model_score, expected.model_score, rtol=1e-7, atol=1e-10)
                np.testing.assert_array_equal(output.predicted_binary_label, expected.predicted_binary_label)
                self.assertIsNone(metrics)
                self.assertGreater(elapsed, 0)
                csv_output = pd.read_csv(io.BytesIO(prediction_csv(output)))
                np.testing.assert_array_equal(csv_output.predicted_binary_label, output.predicted_binary_label)
                self.assertEqual(len(csv_output), 200)

    def test_labeled_evaluation_and_export_preserve_source(self):
        frame = pd.read_csv(SAMPLE).head(5)
        frame["Label"] = ["BENIGN", "DDoS", "PortScan", "Bot", "Infiltration"]
        frame["note"] = "=1+1"
        valid = validate_csv(frame.to_csv(index=False).encode(), FEATURES)
        output, metrics, _ = predict(valid, load_detector("xgb_if"))
        self.assertEqual(metrics["records"], 5)
        self.assertEqual(output["input:Label"].tolist(), frame.Label.tolist())
        decoded = pd.read_csv(io.BytesIO(prediction_csv(output)))
        self.assertEqual(decoded["input:note"].iloc[0], "'=1+1")
        self.assertEqual(output["input:note"].iloc[0], "=1+1")


class DashboardInteractionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entry = str(ROOT / "dashboard/app.py")

    def fresh(self):
        return AppTest.from_file(self.entry, default_timeout=60).run()

    def assert_clean(self, app):
        self.assertFalse(app.exception, [e.message for e in app.exception])
        self.assertFalse(app.error, [e.value for e in app.error])

    def traffic(self):
        app = self.fresh()
        app.radio(key="page").set_value("Traffic Analysis").run()
        return app

    def test_all_pages_render(self):
        app = self.fresh()
        for page in app.radio(key="page").options:
            with self.subTest(page=page):
                app.radio(key="page").set_value(page).run()
                self.assert_clean(app)
                self.assertEqual(app.header[0].value, page)
                if page != "Traffic Analysis":
                    self.assertGreater(len(app.dataframe), 0)
                    self.assertGreater(len(app.get("image")), 0)

    def test_sample_inference_filters_and_downloads(self):
        app = self.traffic()
        self.assertEqual(app.selectbox(key="traffic_model").value, "xgb_if")
        app.radio(key="source").set_value("Provided sample").run()
        app.button(key="analyze").click().run()
        self.assert_clean(app)
        output, metrics, _ = app.session_state["analysis"]
        direct, _, _ = predict(validate_csv(SAMPLE.read_bytes(), FEATURES), load_detector("xgb_if"))
        np.testing.assert_allclose(output.model_score, direct.model_score, rtol=0, atol=1e-12)
        np.testing.assert_array_equal(output.predicted_binary_label, direct.predicted_binary_label)
        self.assertEqual(len(output), 200)
        self.assertIsNone(metrics)
        self.assertEqual(len(app.get("download_button")), 2)
        self.assertFalse(any(m.label in {"Accuracy", "Precision", "Recall", "F1 Score"} for m in app.metric))
        app.selectbox(key="filter_label").set_value("Benign").run()
        self.assertTrue(app.dataframe[-1].value.predicted_label.eq("Benign").all())
        app.text_input(key="search").set_value("NONEXISTENT_ROW_VALUE").run()
        self.assertEqual(len(app.dataframe[-1].value), 0)
        app.selectbox(key="traffic_model").set_value("random_forest").run()
        self.assertNotIn("analysis", app.session_state)
        app.button(key="analyze").click().run()
        self.assert_clean(app)
        self.assertTrue(app.session_state["analysis"][0].model.eq("random_forest").all())

    def test_valid_and_invalid_uploads(self):
        app = self.traffic()
        frame = pd.read_csv(SAMPLE).head(5)
        frame["Label"] = ["BENIGN", "DDoS", "PortScan", "Bot", "Infiltration"]
        app.file_uploader[0].set_value(("valid.csv", frame.to_csv(index=False).encode(), "text/csv")).run()
        app.button(key="analyze").click().run()
        self.assert_clean(app)
        self.assertIsNotNone(app.session_state["analysis"][1])
        self.assertTrue(any(m.label == "Accuracy" for m in app.metric))
        app.file_uploader[0].set_value(("invalid.csv", b"wrong,columns\n1,2", "text/csv")).run()
        self.assertFalse(app.exception)
        self.assertIn("Missing required features", app.error[0].value)
        self.assertNotIn("analysis", app.session_state)

    def test_missing_model_is_actionable(self):
        app = self.traffic()
        app.radio(key="source").set_value("Provided sample").run()
        with patch("dashboard.pages.detector", side_effect=ArtifactError("Missing artifact: models/individual/xgboost/model.joblib. Restore the local trained model.")):
            app.button(key="analyze").click().run()
        self.assertFalse(app.exception)
        self.assertIn("Restore the local trained model", app.error[0].value)
        self.assertNotIn("analysis", app.session_state)

    def test_dashboard_research_metrics_match_sources(self):
        app = self.fresh()
        stored = json.loads((ROOT / "results/hybrid/xgb_if/metrics.json").read_text())
        displayed = {m.label: m.value for m in app.metric}
        for key in ("accuracy", "precision", "recall", "f1_score"):
            self.assertEqual(displayed[key.replace("_", " ").title()], f"{stored[key]:.2%}")
        app.radio(key="page").set_value("Model Comparison").run()
        shown = app.dataframe[0].value
        saved = pd.read_csv(ROOT / "results/comparison/phase4/model_comparison.csv")
        for display, source in [("Accuracy %", "accuracy"), ("Precision %", "precision"), ("Recall %", "recall"), ("F1 %", "f1_score"), ("FPR %", "false_positive_rate")]:
            np.testing.assert_allclose(shown[display], saved[source] * 100, rtol=0, atol=1e-10)


if __name__ == "__main__":
    unittest.main()

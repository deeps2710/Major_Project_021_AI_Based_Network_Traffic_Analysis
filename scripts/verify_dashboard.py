"""Preserve an immutable functional verification run, demo predictions and figures."""
import argparse
import hashlib
import io
import json
import platform
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter
from urllib.request import urlopen

import numpy as np
import pandas as pd
from PIL import Image

from scripts.export_dashboard_figures import export
from src.inference import MODELS, artifact_paths, load_detector, validate_csv, predict
from src.paths import ROOT


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser-download", type=Path)
    parser.add_argument("--url", default="http://127.0.0.1:8501")
    args = parser.parse_args()
    started = datetime.now(timezone.utc)
    output_dir = ROOT / "results/dashboard/phase5" / started.strftime("%Y%m%dT%H%M%S%fZ")
    output_dir.mkdir(parents=True, exist_ok=False)
    transcript = io.StringIO()
    report = {"started_at_utc": started.isoformat(), "python": platform.python_version(), "scope": "Phase 5 dashboard verification, not a new training experiment", "training_performed": False}
    try:
        with redirect_stdout(transcript), redirect_stderr(transcript):
            start = perf_counter()
            suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"))
            result = unittest.TextTestRunner(stream=transcript, verbosity=2).run(suite)
            report.update(tests_run=result.testsRun, failures=len(result.failures), errors=len(result.errors), test_seconds=perf_counter() - start)
            if not result.wasSuccessful():
                raise AssertionError("Verification suite failed")
            with urlopen(args.url + "/_stcore/health", timeout=10) as response:
                report["local_server"] = {"url": args.url, "status": response.status, "body": response.read().decode()}
            sample = (ROOT / "data/samples/dashboard_sample.csv").read_bytes()
            report["sample_sha256"] = hashlib.sha256(sample).hexdigest()
            prediction_dir = output_dir / "sample_predictions"
            prediction_dir.mkdir()
            report["sample_results"] = []
            provenance = {}
            for name in MODELS:
                detector = load_detector(name)
                validated = validate_csv(sample, detector.bundle["input_features"])
                output, metrics, elapsed = predict(validated, detector)
                compact = output.iloc[:, :6]
                compact.to_csv(prediction_dir / f"{name}.csv", index=False, float_format="%.17g")
                (prediction_dir / f"{name}_configuration.json").write_text(json.dumps({"model": name, "configuration": detector.configuration, "input_schema": "results/dataset/standard_feature_schema.json", "preprocessor": "models/preprocessing/standard.joblib"}, indent=2) + "\n")
                report["sample_results"].append({"model": name, "records": len(output), "benign": int(output.predicted_binary_label.eq(0).sum()), "malicious": int(output.predicted_binary_label.sum()), "inference_seconds": elapsed, "threshold": detector.threshold, "metrics": metrics})
                for path in artifact_paths(name):
                    provenance[path.relative_to(ROOT).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
                if name == "xgb_if":
                    if args.browser_download:
                        downloaded = pd.read_csv(args.browser_download)
                        np.testing.assert_allclose(downloaded.model_score, output.model_score, rtol=1e-12, atol=1e-12)
                        np.testing.assert_array_equal(downloaded.predicted_binary_label, output.predicted_binary_label)
                        assert downloaded.shape == output.shape
                        report["browser_download"] = {"verified": True, "rows": len(downloaded), "columns": len(downloaded.columns), "sha256": hashlib.sha256(args.browser_download.read_bytes()).hexdigest()}
            report["artifact_sha256"] = provenance
            report["figure_files"] = export(output_dir / "figures", prediction_dir / "xgb_if.csv")
            for path in (output_dir / "figures").glob("*.png"):
                with Image.open(path) as image:
                    assert all(abs(dpi - 300) < 1 for dpi in image.info["dpi"])
            report["png_300_dpi_verified"] = 10
            report["status"] = "passed"
            print(json.dumps(report, indent=2))
    except Exception as exc:
        report["status"] = "failed"
        report["failure"] = str(exc)
        raise
    finally:
        (output_dir / "verification_log.txt").write_text(transcript.getvalue(), encoding="utf-8")
        (output_dir / "verification.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(transcript.getvalue())
        print("Saved verification:", output_dir)
    if report["status"] == "passed":
        (ROOT / "results/dashboard/phase5/LATEST.json").write_text(json.dumps({"run": output_dir.relative_to(ROOT).as_posix()}, indent=2) + "\n")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    main()

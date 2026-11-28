"""Small regression fixtures for leakage, deduplication and minority preservation."""

import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from src.paths import ROOT
from src.preprocessing.dataset import (
    fingerprints, normalize_category, numeric_frame, prepare_experiment, sample_quotas, transform,
)
from src.preprocessing.inspection import inspect_all, select_and_load, source_manifest


class DatasetPreparationTests(unittest.TestCase):
    def test_numeric_quality_and_canonical_hashes(self):
        raw = pd.DataFrame({"x": ["1", "", "oops", "inf", "-inf", None]})
        values, quality, affected = numeric_frame(raw, ["x"])
        self.assertEqual(quality.iloc[0]["missing"], 2)
        self.assertEqual(quality.iloc[0]["invalid_nonnumeric"], 1)
        self.assertEqual(quality.iloc[0]["positive_infinity"], 1)
        self.assertEqual(quality.iloc[0]["negative_infinity"], 1)
        self.assertEqual(int(affected.sum()), 5)
        self.assertEqual(fingerprints(np.array([[0., np.nan]])), fingerprints(np.array([[-0., np.nan]])))

    def test_minority_quotas(self):
        self.assertEqual(normalize_category("Web Attack \ufffd Brute Force"), "Web Attack - Brute Force")
        self.assertEqual(normalize_category("Web Attack \u2013 XSS"), "Web Attack - XSS")
        counts = {"BENIGN": 10000, "DDoS": 1000, "rare": 7}
        quotas = sample_quotas(counts, target=2000, floor=100)
        self.assertEqual(sum(quotas.values()), 2000)
        self.assertEqual(quotas["rare"], 7)
        self.assertGreaterEqual(quotas["DDoS"], 100)
        self.assertEqual(quotas, sample_quotas(counts, 2000, 100))

    def test_full_inspection_sampling_and_isolated_preprocessing(self):
        (ROOT / "logs").mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=ROOT / "logs") as tmp:
            tmp = Path(tmp)
            data = []
            for category, offset in (("BENIGN", 0), ("DDoS", 1000), ("PortScan", 2000)):
                for i in range(30):
                    data.append({"x": i + offset, "y": str(i * 3 + 2), "constant": 1,
                                 "Fwd Header Length": i, "Fwd Header Length.1": i, " Label": category})
            data.append(data[0].copy())
            conflict = data[1].copy()
            conflict[" Label"] = "PortScan"
            data.append(conflict)
            data[3]["y"] = "bad"
            data[4]["y"] = "Infinity"
            frame = pd.DataFrame(data)
            frame.iloc[:46].to_csv(tmp / "Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv", index=False)
            frame.iloc[46:].to_csv(tmp / "Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv", index=False)
            sources = source_manifest(tmp)
            con, summary, _ = inspect_all(sources, tmp / "audit.sqlite", chunk_size=17)
            self.assertEqual(summary["original_records"], 92)
            self.assertEqual(summary["conflicting_records_removed"], 2)
            self.assertEqual(summary["nonconflicting_duplicate_records_removed"], 1)
            self.assertEqual(summary["eligible_unique_records"], 89)
            self.assertEqual(summary["redundant_alias_columns_removed"], ["Fwd Header Length.1"])
            values, metadata, features, quotas = select_and_load(con, sources, summary, target=60, category_floor=10, chunk_size=19)
            again = select_and_load(con, sources, summary, target=60, category_floor=10, chunk_size=11)
            self.assertTrue(np.array_equal(values, again[0], equal_nan=True))
            self.assertEqual(metadata.record_id.tolist(), again[1].record_id.tolist())
            con.close()
            self.assertEqual(len(metadata), 60)
            bundle, parts, _ = prepare_experiment(values, metadata, features, "unseen_attack", "DDoS")
            self.assertNotIn("constant", bundle["output_features"])
            for split in ("train", "validation"):
                self.assertNotIn("DDoS", metadata.iloc[parts[split]].attack_category.tolist())
            self.assertEqual(int((metadata.iloc[parts["test"]].attack_category == "DDoS").sum()), quotas["DDoS"])
            # Mutating held-out/test values cannot change any fitted training statistic.
            changed = values.copy()
            changed[parts["test"], 0] += 1e9
            old_stats = bundle["imputer"].statistics_.copy()
            transform(changed[parts["test"]], bundle)
            self.assertTrue(np.array_equal(old_stats, bundle["imputer"].statistics_))


if __name__ == "__main__":
    unittest.main()

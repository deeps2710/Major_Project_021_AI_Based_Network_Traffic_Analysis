"""Regression checks for continuous-score metrics and validation threshold selection."""

import unittest
import numpy as np
from sklearn.metrics import average_precision_score, roc_auc_score
from src.evaluation.metrics import binary_metrics, select_threshold
from src.models.autoencoder import reconstruction_error


class EvaluationTests(unittest.TestCase):
    def test_confusion_metrics_and_continuous_auc(self):
        y = np.array([0, 0, 1, 1])
        scores = np.array([.1, .7, .4, .8])
        m = binary_metrics(y, scores, .5)
        for key in ("true_positives", "true_negatives", "false_positives", "false_negatives"):
            self.assertEqual(m[key], 1)
        self.assertEqual(m["f1_score"], .5)
        self.assertEqual(m["specificity"], .5)
        self.assertEqual(m["roc_auc"], roc_auc_score(y, scores))
        self.assertEqual(m["average_precision"], average_precision_score(y, scores))
        self.assertNotEqual(m["roc_auc"], roc_auc_score(y, scores >= .5))

    def test_small_validation_search_and_reference(self):
        y = np.array([0, 0, 0, 1, 1, 1])
        scores = np.array([.05, .1, .2, .3, .4, .9])
        threshold, table = select_threshold(y, scores, .5, supervised=True)
        self.assertLessEqual(len(table), 73)
        self.assertEqual(int(table.selected.sum()), 1)
        self.assertTrue(table.is_reference.any())
        self.assertEqual(binary_metrics(y, scores, threshold)["f1_score"], 1)
        self.assertEqual(threshold, table.sort_values(["f1_score", "false_positive_rate", "recall", "threshold"], ascending=[False, True, False, True]).iloc[0].threshold)

    def test_mse_not_sum_and_batch_alignment(self):
        class ZeroReconstructor:
            def predict(self, x):
                return np.zeros_like(x)
        x = np.array([[1., 3.], [2., 4.], [3., 5.]])
        result = reconstruction_error(ZeroReconstructor(), x, batch_size=2)
        np.testing.assert_allclose(result, [5., 10., 17.])

    def test_nonfinite_scores_rejected(self):
        with self.assertRaises(ValueError):
            select_threshold([0, 1], [0., np.nan])


if __name__ == "__main__":
    unittest.main()

import unittest
import numpy as np
from src.models.hybrid import fit_normalization, fusion_score, assert_rule_equivalence


class HybridTests(unittest.TestCase):
    def test_margins_preserve_rules_at_boundary_and_outside_validation_range(self):
        p = np.array([.2, .5, .8, 0, 1])
        a = np.array([-100, .7, .1, 200, .7])
        norm = fit_normalization(np.linspace(.1, .9, 100), np.linspace(.2, 1, 100))
        for strategy in ('or', 'and'):
            cfg = dict(strategy=strategy, normalization=norm, supervised_threshold=.5, anomaly_threshold=.7)
            scores = fusion_score(p, a, cfg)
            assert_rule_equivalence(p, a, cfg, scores)
            self.assertGreater(len(np.unique(scores)), 2)

    def test_frozen_normalization_does_not_depend_on_test_distribution(self):
        norm = fit_normalization(np.arange(10)/10, np.arange(10))
        cfg = dict(strategy='weighted', normalization=norm, supervised_weight=.75)
        scores = fusion_score([.2, .2, .2], [-100, 4.5, 1000], cfg)
        np.testing.assert_allclose(scores, [.15, .275, .4])
        self.assertEqual(norm['anomaly']['lower'], .09)


if __name__ == '__main__':
    unittest.main()

import importlib.util
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('commercial_model', HERE / 'commercial_model.py')
model = importlib.util.module_from_spec(spec)
spec.loader.exec_module(model)


class CommercialTests(unittest.TestCase):
    def setUp(self):
        self.packages = [
            {'id': 'WP-INTEGRATION', 'revision': 1, 'approval': 'synthetic_approved', 'sections': ['CAP-A', 'CAP-B', 'CAP-A'], 'role_days': {'engineer': '12'}},
            {'id': 'WP-RELEASE', 'revision': 1, 'approval': 'synthetic_approved', 'sections': ['CAP-B', 'CAP-C'], 'role_days': {'engineer': '3'}},
        ]
        self.rates = {'engineer': '1000'}

    def test_shared_wp_counted_once_and_fixed_price_blocked(self):
        unbounded = [{'bounded': False, 'client_accepted': False, 'reviewed': True}]
        scenario = model.calculate(self.packages, self.rates, unbounded)
        self.assertEqual(scenario['cost'], '15000')
        self.assertEqual(scenario['wp_refs'], ['WP-INTEGRATION@1', 'WP-RELEASE@1'])
        self.assertEqual(scenario['role_days'], {'engineer': '15'})
        self.assertEqual(scenario['links']['WP-INTEGRATION'], ['CAP-A', 'CAP-B'])
        self.assertEqual(scenario['eligibility'], 'conditional_only')
        self.assertFalse(scenario['unconditional_offer'])
        with self.assertRaises(model.ScenarioError):
            model.calculate(self.packages + [self.packages[0]], self.rates, unbounded)
        with self.assertRaises(model.ScenarioError):
            model.calculate(self.packages, {'engineer': 'NaN'}, unbounded)
        with self.assertRaises(model.ScenarioError):
            model.no_bid('agent', 'unbounded')
        self.assertEqual(model.no_bid('human', 'unbounded')['decision'], 'no_bid')

    def test_accepted_bounds_and_selective_amendment(self):
        bounded = [{'bounded': True, 'client_accepted': True, 'reviewed': True}]
        self.assertEqual(model.calculate(self.packages, self.rates, bounded)['eligibility'], 'qualified_candidate')
        dependencies = {'answer-A': ['src-A'], 'answer-B': ['src-B'], 'estimate-integration': ['src-A'], 'scenario': ['src-A', 'src-B']}
        self.assertEqual(model.affected(['src-A'], dependencies), ['answer-A', 'estimate-integration', 'scenario'])
        partial = [{'bounded': True, 'client_accepted': False, 'reviewed': True}]
        self.assertEqual(model.calculate(self.packages, self.rates, partial)['eligibility'], 'conditional_only')

import copy
import importlib.util
import json
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('context_model', HERE / 'context_model.py')
model = importlib.util.module_from_spec(spec)
spec.loader.exec_module(model)


class ContextTests(unittest.TestCase):
    def setUp(self):
        self.fragments = model.ingest(json.loads((HERE / 'fixtures/context/fragments.json').read_text()))

    def test_primary_first_required_links_budget_and_unclassified(self):
        with self.assertRaises(model.ContextError):
            model.ingest(list(reversed(self.fragments)))
        with self.assertRaises(model.ContextError):
            model.select(self.fragments, 'Q1', ['missing'], [], 99)
        with self.assertRaises(model.ContextError):
            model.select(self.fragments, 'Q1', ['F-ANNEX'], [], 8)
        selected = model.select(self.fragments, 'Q1', ['F-ANNEX'], [], 12)
        self.assertEqual(selected['fragments'], [{'id':'F-ANNEX','anchor':'annex.md#interfaces'}, {'id':'F-RFP','anchor':'rfp.md#scope'}])
        self.assertEqual(selected['unclassified'], [])
        self.assertEqual(selected['retained_unclassified'], ['F-UNKNOWN'])
        linked = model.select(self.fragments, 'Q1', ['F-UNKNOWN'], [], 12)
        self.assertEqual(linked['fragments'][0], {'id': 'F-UNKNOWN', 'anchor': 'annex.md#unknown'})
        self.assertEqual(linked['unclassified'], ['F-UNKNOWN'])

    def test_reviewed_baseline_reuse_and_evidence_invalidation(self):
        evidence = [f for f in self.fragments if f['id'] in {'F-RFP', 'F-ANNEX'}]
        candidate = model.baseline_candidate(evidence)
        check = model.checked(candidate, evidence)
        with self.assertRaises(model.ContextError):
            model.publish(candidate, check, 'reject')
        with self.assertRaises(model.ContextError):
            model.publish(candidate, model.checked(candidate, []), 'synthetic_approve')
        baseline = model.publish(candidate, check, 'synthetic_approve')
        self.assertEqual(model.member_route(None, evidence), 'baseline_required')
        self.assertEqual(model.member_route(candidate, evidence), 'baseline_required')
        self.assertEqual(model.member_route(baseline, evidence), 'baseline_reuse')
        self.assertTrue(model.check_cache_hit(check, candidate, evidence))
        changed = copy.deepcopy(evidence)
        changed[1]['anchor'] = 'annex.md#revised'
        self.assertEqual(model.member_route(baseline, changed), 'baseline_required')
        self.assertFalse(model.check_cache_hit(check, candidate, changed))
        first = model.select(self.fragments, 'Q1', ['F-ANNEX'], [], 12)
        second = model.select(self.fragments, 'Q2', [], [], 12)
        self.assertNotEqual(first, second)
        self.assertIn({'id': 'F-RFP', 'anchor': 'rfp.md#scope'}, first['fragments'])
        self.assertIn({'id': 'F-RFP', 'anchor': 'rfp.md#scope'}, second['fragments'])

import copy
import importlib.util
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
spec = importlib.util.spec_from_file_location('package_review', HERE / 'package_review.py')
review = importlib.util.module_from_spec(spec)
spec.loader.exec_module(review)


class PackageReviewTests(unittest.TestCase):
    def setUp(self):
        self.package = json.loads((HERE / 'fixtures/review/package.json').read_text())
        self.bundle = json.loads((HERE / 'fixtures/review/partial-bundle.json').read_text())

    def test_partial_bundle_preserves_independent_dispositions(self):
        result = review.inspect(self.package, self.bundle)
        self.assertEqual(result['component_dispositions'], {'ANS-TEXT@1': 'accepted', 'ASM-1@1': 'changes_requested', 'DES-1@1': 'accepted', 'WP-1@1': 'pending'})
        self.assertFalse(result['complete_review'])
        self.assertFalse(result['dependent_accepted'])
        self.assertEqual(result['staged_edit']['target'], 'ASM-1@1')

    def test_stale_and_incompatible_acceptance_refused(self):
        bad = copy.deepcopy(self.bundle)
        bad['accept_dependent'] = True
        with self.assertRaises(review.BundleError):
            review.inspect(self.package, bad)
        bad = copy.deepcopy(self.bundle)
        bad['items'][1]['target'] = 'ASM-1@0'
        with self.assertRaises(review.BundleError):
            review.inspect(self.package, bad)
        bad = copy.deepcopy(self.bundle)
        bad['base'] = 'SNAP-OLD'
        with self.assertRaises(review.BundleError):
            review.inspect(self.package, bad)

    def test_incomplete_basis_and_nonboolean_acceptance_refused(self):
        package = copy.deepcopy(self.package)
        del next(x for x in package['components'] if x['kind'] == 'wp_estimate')['basis']
        with self.assertRaises(review.BundleError):
            review.inspect(package, self.bundle)
        bad = copy.deepcopy(self.bundle)
        bad['accept_dependent'] = 'yes'
        with self.assertRaises(review.BundleError):
            review.inspect(self.package, bad)

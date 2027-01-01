import importlib.util
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('reviews', HERE / 'review_store.py')
reviews = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reviews)


class ReviewTests(unittest.TestCase):
    def test_exact_candidate_and_no_duplicate_decision(self):
        with tempfile.TemporaryDirectory() as temp:
            store = reviews.Reviews(Path(temp) / 'review.sqlite')
            digest = store.stage('C1', 1, 'SNAP1', {'answer': 'one'})
            store.request('AP1', 'C1', 1, 'SNAP1', digest)
            store.ensure_request('AP1', 'C1', 1, 'SNAP1', digest)
            store.bind_run('AP1', 'RUN1')
            store.bind_run('AP1', 'RUN1')
            with self.assertRaises(reviews.ReviewError):
                store.ensure_request('AP1', 'C1', 1, 'SNAP1', digest)
            with self.assertRaises(reviews.ReviewError):
                store.bind_run('AP1', 'RUN2')
            kwargs = dict(actor='reviewer', actor_kind='human', outcome='approved', dagu_run='RUN1', dagu_status='succeeded', current_base='SNAP1')
            for change in ({'actor_kind': 'agent'}, {'current_base': 'SNAP2'}, {'dagu_run': 'RUN2'}, {'dagu_status': 'waiting'}):
                with self.assertRaises(reviews.ReviewError):
                    store.reconcile('AP1', **dict(kwargs, **change))
            store.reconcile('AP1', **kwargs)
            with self.assertRaises(reviews.ReviewError):
                store.reconcile('AP1', **kwargs)
            self.assertEqual(store.db.execute('SELECT COUNT(*) FROM decision').fetchone()[0], 1)
            store.close()

    def test_revision_supersedes_and_rejection_or_changes_recorded(self):
        for outcome, status in [('rejected', 'rejected'), ('changes_requested', 'waiting')]:
            with self.subTest(outcome=outcome), tempfile.TemporaryDirectory() as temp:
                store = reviews.Reviews(Path(temp) / 'review.sqlite')
                first = store.stage('C1', 1, 'SNAP1', {'answer': 'one'})
                store.request('AP1', 'C1', 1, 'SNAP1', first)
                store.bind_run('AP1', 'RUN1')
                second = store.stage('C1', 2, 'SNAP1', {'answer': 'two'})
                with self.assertRaises(reviews.ReviewError):
                    store.reconcile('AP1', actor='reviewer', actor_kind='human', outcome='approved', dagu_run='RUN1', dagu_status='succeeded', current_base='SNAP1')
                store.request('AP2', 'C1', 2, 'SNAP1', second)
                store.bind_run('AP2', 'RUN2')
                store.reconcile('AP2', actor='reviewer', actor_kind='human', outcome=outcome, dagu_run='RUN2', dagu_status=status, current_base='SNAP1', review_iteration=1 if outcome == 'changes_requested' else 0)
                self.assertEqual(store.db.execute('SELECT state FROM request WHERE id=?', ('AP1',)).fetchone()[0], 'superseded')
                self.assertEqual(store.db.execute('SELECT outcome FROM decision WHERE request_id=?', ('AP2',)).fetchone()[0], outcome)
                store.close()

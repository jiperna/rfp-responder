import importlib.util
import shutil
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('ledger', HERE / 'ledger.py')
ledger = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ledger)


class LedgerTests(unittest.TestCase):
    def test_recovery_at_each_phase_and_duplicate_retry(self):
        for fault in ('intent', 'pointer', 'index', 'after_receipt'):
            with self.subTest(fault=fault), tempfile.TemporaryDirectory() as root:
                store = ledger.Ledger(root)
                epoch = store.admit('controller')
                with self.assertRaises(ledger.InjectedCrash):
                    store.publish('controller', epoch, 'key-1', 'GENESIS', {'answer': 'synthetic'}, crash=fault)
                store.close()
                store = ledger.Ledger(root)
                result = store.publish('controller', epoch, 'key-1', 'GENESIS', {'answer': 'synthetic'})
                self.assertEqual(store.read_current(result), {'answer': 'synthetic'})
                self.assertEqual(store.db.execute('SELECT COUNT(*) FROM receipts').fetchone()[0], 1)
                self.assertEqual(store.publish('controller', epoch, 'key-1', 'GENESIS', {'answer': 'synthetic'}), result)
                with self.assertRaises(ledger.ProtocolError):
                    store.publish('controller', epoch, 'key-1', 'GENESIS', {'answer': 'changed'})
                store.close()

    def test_rejects_mixed_index_and_corrupt_snapshot(self):
        with tempfile.TemporaryDirectory() as root:
            store = ledger.Ledger(root)
            epoch = store.admit('A')
            snapshot = store.publish('A', epoch, 'one', 'GENESIS', {'answer': 'one'})
            with store.db:
                store.db.execute('UPDATE projection SET content=? WHERE snapshot=?', ('{"answer":"other"}', snapshot))
            with self.assertRaises(ledger.ProtocolError):
                store.read_current(snapshot)
            store.rebuild_index()
            (store.snapshots / (snapshot + '.json')).write_text('{"answer":"corrupt"}')
            with self.assertRaises(ledger.ProtocolError):
                store.read_current(snapshot)
            with self.assertRaises(ledger.ProtocolError):
                store.rebuild_index()
            store.close()

    def test_uncertain_protected_ledger_refused_but_index_rebuilds(self):
        for damage in ('metadata', 'receipts'):
            with self.subTest(damage=damage), tempfile.TemporaryDirectory() as root:
                store = ledger.Ledger(root)
                store.admit('A')
                with store.db:
                    if damage == 'metadata':
                        store.db.execute("DELETE FROM meta WHERE key='epoch'")
                    else:
                        store.db.execute('DROP TABLE receipts')
                store.close()
                with self.assertRaises(ledger.ProtocolError):
                    ledger.Ledger(root)
        with tempfile.TemporaryDirectory() as root:
            store = ledger.Ledger(root)
            epoch = store.admit('A')
            snapshot = store.publish('A', epoch, 'one', 'GENESIS', {'answer': 'one'})
            with store.db:
                store.db.execute('DROP TABLE projection')
            store.close()
            store = ledger.Ledger(root)
            with self.assertRaises(ledger.ProtocolError):
                store.read_current(snapshot)
            store.rebuild_index()
            self.assertEqual(store.read_current(snapshot), {'answer': 'one'})
            store.close()

    def test_quiescent_copy_retains_snapshot_fence_and_receipt(self):
        with tempfile.TemporaryDirectory() as temp:
            original = Path(temp) / 'original'
            backup = Path(temp) / 'backup'
            store = ledger.Ledger(original)
            epoch = store.admit('A')
            snapshot = store.publish('A', epoch, 'key', 'GENESIS', {'answer': 'one'})
            store.close()
            shutil.copytree(original, backup)
            restored = ledger.Ledger(backup)
            self.assertEqual(restored.read_current(snapshot), {'answer': 'one'})
            self.assertEqual(restored.get('epoch'), str(epoch))
            self.assertEqual(restored.publish('A', epoch, 'key', 'GENESIS', {'answer': 'one'}), snapshot)
            restored.close()

    def test_fence_terminal_and_index_rebuild(self):
        with tempfile.TemporaryDirectory() as root:
            store = ledger.Ledger(root)
            first = store.admit('A')
            with self.assertRaises(ledger.ProtocolError):
                store.admit('B')
            second = store.admit('B', replace=True)
            with self.assertRaises(ledger.ProtocolError):
                store.publish('A', first, 'old', 'GENESIS', {'v': 1})
            snapshot = store.publish('B', second, 'new', 'GENESIS', {'v': 2})
            with store.db:
                store.db.execute('DELETE FROM projection')
            with self.assertRaises(ledger.ProtocolError):
                store.read_current(snapshot)
            store.rebuild_index()
            self.assertEqual(store.read_current(snapshot), {'v': 2})
            with self.assertRaises(ledger.ProtocolError):
                store.publish('B', second, 'stale', 'GENESIS', {'v': 3})
            store.terminate('B', second)
            with self.assertRaises(ledger.ProtocolError):
                store.publish('B', second, 'late', snapshot, {'v': 4})
            with self.assertRaises(ledger.ProtocolError):
                store.admit('C')
            store.close()

import copy
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('wire', HERE / 'wire.py')
wire = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wire)


class WireTests(unittest.TestCase):
    def setUp(self):
        self.req = json.loads((HERE / 'wire-request.json').read_text())

    def test_request_rejects_bad_fields(self):
        for field, value in [('operation_id', 'other'), ('controller_epoch', True), ('input_generation', 0), ('snapshot_id', '$(touch bad)'), ('target_refs', [{'id': 'Q', 'revision': 0}]), ('mode', 'unknown')]:
            with self.subTest(field=field):
                bad = copy.deepcopy(self.req)
                bad[field] = value
                with self.assertRaises((ValueError, TypeError)):
                    wire.validate_request(bad)

    def test_result_guard_refuses_missing_and_corrupt_result(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            request, result, output = root / 'request', root / 'result', root / 'output'
            request.write_text(json.dumps(self.req))
            env = dict(os.environ, DAGU_OUTPUT_FILE=str(output))
            cmd = [sys.executable, str(HERE / 'wire.py'), 'guard', str(request), str(result)]
            self.assertNotEqual(subprocess.run(cmd, env=env, capture_output=True).returncode, 0)
            subprocess.run([sys.executable, str(HERE / 'wire.py'), 'invoke', str(request), str(result)], check=True)
            for field, value in [('control', {'next_action': 'unknown'}), ('execution_id', 'wrong'), ('status', 'failed'), ('outputs', {})]:
                original = json.loads(result.read_text())
                bad = dict(original, **{field: value})
                result.write_text(json.dumps(bad))
                self.assertNotEqual(subprocess.run(cmd, env=env, capture_output=True).returncode, 0, field)
                result.write_text(json.dumps(original))
            self.assertEqual(subprocess.run(cmd, env=env, capture_output=True).returncode, 0)

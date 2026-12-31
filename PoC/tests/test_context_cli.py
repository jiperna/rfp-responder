import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]


class ContextCLITests(unittest.TestCase):
    def test_staged_correction_not_active_and_stale_refused(self):
        with tempfile.TemporaryDirectory() as temp:
            env = dict(os.environ, POC_STATE_DIR=temp)
            def run(op):
                return subprocess.run([sys.executable, str(HERE / 'context_cli.py'), op], env=env, text=True, capture_output=True)
            for op in ('primary', 'supporting', 'synthesize', 'adversarial-check', 'synthetic-review', 'publish', 'stage-correction'):
                self.assertEqual(run(op).returncode, 0, op)
            state_path = Path(temp) / 'context.json'
            before = json.loads(state_path.read_text())
            self.assertNotEqual(run('apply-correction').returncode, 0)
            self.assertEqual(json.loads(state_path.read_text()), before)
            before['baseline']['revision'] = 2
            state_path.write_text(json.dumps(before))
            self.assertNotEqual(run('synthetic-approve-correction').returncode, 0)
            self.assertEqual(json.loads(state_path.read_text())['pending_correction']['status'], 'staged')

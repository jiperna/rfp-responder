import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]


class CommercialCLITests(unittest.TestCase):
    def test_scenario_prerequisites_and_stale_candidate(self):
        with tempfile.TemporaryDirectory() as temp:
            env = dict(os.environ, POC_STATE_DIR=temp)
            def run(op):
                return subprocess.run([sys.executable, str(HERE / 'commercial_cli.py'), op], env=env, capture_output=True, text=True)
            self.assertEqual(run('initialize').returncode, 0)
            self.assertNotEqual(run('activate').returncode, 0)
            self.assertEqual(run('calculate').returncode, 0)
            path = Path(temp) / 'commercial.json'
            state = json.loads(path.read_text())
            state['phase'] = 2
            path.write_text(json.dumps(state))
            self.assertNotEqual(run('publish').returncode, 0)
            self.assertEqual(json.loads(path.read_text())['scenarios'], [])

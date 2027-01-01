import json
import subprocess
import tempfile
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import codex_adapter


class CodexAdapterTests(unittest.TestCase):
    def events(self, item, usage=True):
        data = [{'type': 'thread.started', 'thread_id': 'thread-1'}, {'type': 'item.completed', 'item': item}]
        data.append({'type': 'turn.completed', **({'usage': {'input_tokens': 2, 'output_tokens': 1}} if usage else {})})
        return '\n'.join(json.dumps(x) for x in data)

    def test_usage_unknown_and_tool_action_refused(self):
        result = {'task_id': 'TASK-REQUIREMENT', 'requirement': 'synthetic', 'unknowns': []}
        thread, output, usage, _ = codex_adapter.parse_events(self.events({'type': 'agent_message', 'text': json.dumps(result)}, False), 'TASK-REQUIREMENT')
        self.assertEqual(thread, 'thread-1')
        self.assertIsNone(usage)
        self.assertEqual(output, result)
        with self.assertRaises(ValueError):
            codex_adapter.parse_events(self.events({'type': 'command_execution', 'text': 'bad'}), 'TASK-REQUIREMENT')
        with self.assertRaises(ValueError):
            codex_adapter.parse_events(self.events({'type': 'agent_message', 'text': json.dumps(dict(result, task_id='wrong'))}), 'TASK-REQUIREMENT')

    def test_existing_attempt_directory_refused_without_overwriting(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / 'attempt'
            output.mkdir()
            (output / 'result.json').write_text('old-result')
            proc = subprocess.run([sys.executable, str(HERE / 'codex_adapter.py'), '--task', 'requirement', '--output-dir', str(output), '--codex', '/usr/bin/false'], capture_output=True, text=True)
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual((output / 'result.json').read_text(), 'old-result')

    def test_adapter_writes_isolated_result_from_valid_events(self):
        with tempfile.TemporaryDirectory() as temp:
            fake = Path(temp) / 'fake-codex'
            events = self.events({'type': 'agent_message', 'text': json.dumps({'task_id': 'TASK-REQUIREMENT', 'requirement': 'synthetic', 'unknowns': []})})
            fake.write_text('#!/bin/sh\nprintf \'%s\\n\' ' + ' '.join("'" + line + "'" for line in events.splitlines()) + '\n')
            fake.chmod(0o755)
            output = Path(temp) / 'attempt'
            proc = subprocess.run([sys.executable, str(HERE / 'codex_adapter.py'), '--task', 'requirement', '--output-dir', str(output), '--codex', str(fake)], capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(json.loads((output / 'result.json').read_text())['task_id'], 'TASK-REQUIREMENT')
            self.assertEqual(json.loads((output / 'manifest.json').read_text())['usage']['input_tokens'], 2)

    def test_injected_failure_and_timeout_are_not_success(self):
        for mode, body, expected in [('failure', 'exit 75', 'failed'), ('timeout', 'exec /bin/sleep 5', 'timeout')]:
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as temp:
                fake = Path(temp) / 'fake-codex'
                fake.write_text('#!/bin/sh\n' + body + '\n')
                fake.chmod(0o755)
                output = Path(temp) / 'attempt'
                proc = subprocess.run([sys.executable, str(HERE / 'codex_adapter.py'), '--task', 'requirement', '--output-dir', str(output), '--codex', str(fake), '--timeout', '1'], capture_output=True, text=True, timeout=5)
                self.assertNotEqual(proc.returncode, 0)
                self.assertEqual(json.loads((output / 'manifest.json').read_text())['status'], expected)
                self.assertFalse((output / 'result.json').exists())

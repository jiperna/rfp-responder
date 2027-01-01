#!/usr/bin/env python3
"""One allowlisted synthetic Codex invocation per process; no API-key fallback."""
import argparse
import hashlib
import json
import os
import subprocess
import tempfile
import time
from pathlib import Path
from wire import atomic_json

HERE = Path(__file__).resolve().parent
TASKS = {'requirement': ('requirement.prompt.txt', 'requirement-guidance.md', 'TASK-REQUIREMENT'),
         'boundary': ('boundary.prompt.txt', 'boundary-guidance.md', 'TASK-BOUNDARY')}
MODEL = 'gpt-6.1-terra'
SCHEMA = HERE / 'codex/requirement.schema.json'


def parse_events(lines, expected):
    messages = []
    thread = None
    usage = None
    item_types = []
    completed = False
    for line in lines.splitlines():
        event = json.loads(line)
        if event.get('type') == 'thread.started':
            thread = event.get('thread_id')
        elif event.get('type') == 'turn.completed':
            completed = True
            usage = event.get('usage')
        elif event.get('type') in {'turn.failed', 'error'}:
            raise ValueError('Codex turn failed')
        elif event.get('type') == 'item.started' and event.get('item', {}).get('type') not in {'agent_message', 'reasoning'}:
            raise ValueError('unexpected agent action')
        elif event.get('type') == 'item.completed':
            item = event.get('item', {})
            item_types.append(item.get('type'))
            if item.get('type') == 'agent_message':
                messages.append(item.get('text'))
    if not thread or not completed or len(messages) != 1 or any(kind != 'agent_message' for kind in item_types):
        raise ValueError('missing thread or unexpected agent actions')
    result = json.loads(messages[0])
    if set(result) != {'task_id', 'requirement', 'unknowns'} or result['task_id'] != expected or not isinstance(result['requirement'], str) or not result['requirement'] or not isinstance(result['unknowns'], list) or not all(isinstance(x, str) for x in result['unknowns']):
        raise ValueError('invalid structured result')
    return thread, result, usage, item_types


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--task', choices=sorted(TASKS), required=True)
    p.add_argument('--output-dir', type=Path, required=True)
    p.add_argument('--codex', default='codex')
    p.add_argument('--timeout', type=int, default=120)
    args = p.parse_args()
    output = args.output_dir.resolve()
    output.mkdir(parents=True, exist_ok=False)
    prompt_name, guidance_name, expected = TASKS[args.task]
    guidance = (HERE / 'codex' / guidance_name).read_text()
    prompt = (HERE / 'codex' / prompt_name).read_text() + '\n' + guidance
    schema = SCHEMA.read_bytes()
    env = {k: v for k, v in os.environ.items() if not k.startswith('OPENAI_') and k != 'CODEX_API_KEY'}
    started = time.monotonic()
    with tempfile.TemporaryDirectory(prefix='rfp-codex-task-') as workspace:
        command = [args.codex, 'exec', '--json', '--ephemeral', '--ignore-user-config', '--sandbox', 'read-only', '--skip-git-repo-check', '-C', workspace, '--output-schema', str(SCHEMA), '--model', MODEL, '-']
        try:
            proc = subprocess.run(command, input=prompt, env=env, text=True, capture_output=True, timeout=args.timeout)
        except subprocess.TimeoutExpired:
            atomic_json(output / 'manifest.json', {'task': args.task, 'status': 'timeout', 'usage': None, 'timeout_seconds': args.timeout})
            return 124
    if proc.returncode != 0:
        atomic_json(output / 'manifest.json', {'task': args.task, 'status': 'failed', 'exit_code': proc.returncode, 'usage': None})
        return proc.returncode or 1
    try:
        thread, result, usage, item_types = parse_events(proc.stdout, expected)
    except (ValueError, KeyError, TypeError, json.JSONDecodeError):
        atomic_json(output / 'manifest.json', {'task': args.task, 'status': 'invalid_output', 'usage': None})
        return 2
    atomic_json(output / 'result.json', result)
    atomic_json(output / 'manifest.json', {
        'task': args.task, 'status': 'success', 'thread_id': thread,
        'prompt_sha256': hashlib.sha256(prompt.encode()).hexdigest(),
        'schema_sha256': hashlib.sha256(schema).hexdigest(), 'usage': usage,
        'duration_seconds': round(time.monotonic() - started, 3), 'item_types': item_types,
        'inlined_synthetic_guidance': {'file': guidance_name, 'sha256': hashlib.sha256(guidance.encode()).hexdigest()}, 'requested_model': MODEL, 'actual_model': 'not_observed_in_json_events',
        'stderr_warning_lines': sum('WARN' in line for line in proc.stderr.splitlines()),
        'plugin_warning_seen': any('plugin' in line.lower() and 'WARN' in line for line in proc.stderr.splitlines()),
        'flags': ['--json', '--ephemeral', '--ignore-user-config', '--sandbox=read-only', '--skip-git-repo-check', '--model=' + MODEL],
        'login': 'ChatGPT login reported by codex login status',
        'environment': 'OPENAI_* and CODEX_API_KEY removed; no explicit model connection or fallback',
        'limitations': ['native CLI skill loading not tested; guidance was inlined', 'host and built-in configuration isolation not proven', 'read-only sandbox is not a read-access boundary', 'model identity not returned by JSON events']})
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

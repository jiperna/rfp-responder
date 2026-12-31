#!/usr/bin/env python3
"""Probe guarded nested Dagu loops with a deep child failure and explicit retry."""
import argparse
import json
import os
import shutil
import subprocess
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dagu', default='dagu')
    p.add_argument('--runs-dir', type=Path, default=HERE / '.runs')
    args = p.parse_args()
    version = subprocess.run([args.dagu, 'version'], check=True, text=True, capture_output=True).stdout.strip()
    if version != '2.32.1':
        p.error('requires Dagu 2.32.1')
    root = (args.runs_dir / ('guarded-nested-' + uuid.uuid4().hex)).resolve()
    state = root / 'state'
    state.mkdir(parents=True)
    shutil.copyfile(HERE / 'fixture.json', state / 'state.json')
    env = dict(os.environ, DAGU_HOME=str(root / 'home'), DAGU_SKIP_EXAMPLES='true')
    dag = str(HERE / 'dags/poc-controller-guarded.yaml')
    start = [args.dagu, 'start', '--recursive-output', '--run-id', 'nested', dag, '--', f'state_dir={state}', f'poc_dir={HERE / "fault_injector"}']
    first = subprocess.run(start, env=env, text=True, capture_output=True, timeout=60)
    (root / 'first.stdout.log').write_text(first.stdout)
    (root / 'first.stderr.log').write_text(first.stderr)
    before = json.loads((state / 'state.json').read_text())
    (root / 'before-retry.json').write_text(json.dumps(before, indent=2) + '\n')
    retry_cmd = [args.dagu, 'retry', '--run-id', 'nested', dag]
    retry = subprocess.run(retry_cmd, env=env, text=True, capture_output=True, timeout=60)
    (root / 'retry.stdout.log').write_text(retry.stdout)
    (root / 'retry.stderr.log').write_text(retry.stderr)
    after = json.loads((state / 'state.json').read_text())
    (root / 'after-retry.json').write_text(json.dumps(after, indent=2) + '\n')
    queries = [(e['route'], e['scope']) for e in after['trace'] if e['operation'] == 'query-controller']
    acks = [(e['scope'], e['generation']) for e in after['trace'] if e['operation'] == 'ack']
    checks = {'deep_failure_stops_root': first.returncode != 0 and (state / 'injected-failure').exists(),
              'no_member_or_ack_before_retry': not any(e['operation'] in {'member', 'ack'} for e in before['trace']),
              'explicit_retry_succeeds': retry.returncode == 0,
              'fifo_and_reopen_preserved': queries == [('process_scope', 'A'), ('process_scope', 'B'), ('process_scope', 'A'), ('process_scope', 'C'), ('empty', 'none')],
              'one_ack_per_generation': acks == [('A', 1), ('B', 1), ('A', 2), ('C', 2)]}
    report = {'probe': 'guarded-nested-retry', 'dagu_version': version, 'commands': [start, retry_cmd], 'checks': checks,
              'queries': queries, 'acks': acks, 'verdict': 'PASS' if all(checks.values()) else 'FAIL',
              'scope': 'synthetic local single-writer fixture; candidate is not the agreed product implementation'}
    (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
    print('Evidence:', root)
    return 0 if all(checks.values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())

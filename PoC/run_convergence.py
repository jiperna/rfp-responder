#!/usr/bin/env python3
"""Probe independent work, blocked yield, empty and terminal in real Dagu loops."""
import argparse
import json
import os
import subprocess
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dagu', default='dagu')
    p.add_argument('--runs-dir', type=Path, default=HERE / '.runs')
    args = p.parse_args()
    version = subprocess.run([args.dagu, 'version'], check=True, capture_output=True, text=True).stdout.strip()
    if version != '2.32.1':
        p.error('requires Dagu 2.32.1')
    root = (args.runs_dir / ('convergence-' + uuid.uuid4().hex)).resolve()
    root.mkdir(parents=True)
    env = dict(os.environ, DAGU_HOME=str(root / 'home'), DAGU_SKIP_EXAMPLES='true')
    base = {'change_applied': True, 'bid_complete': False, 'trace': [], 'scopes': [
        {'id': 'A', 'generation': 1, 'reviewed': 0, 'blocked': True, 'members': [{'id': 'A1', 'reviewed': 0}]},
        {'id': 'B', 'generation': 1, 'reviewed': 0, 'members': [{'id': 'B1', 'reviewed': 0}]}]}
    outcomes = {}
    for case in ('mixed', 'blocked', 'empty', 'terminal'):
        fixture = json.loads(json.dumps(base))
        if case == 'blocked':
            fixture['scopes'][1]['blocked'] = True
        elif case == 'empty':
            for scope in fixture['scopes']:
                scope['reviewed'] = scope['generation']
        elif case == 'terminal':
            fixture['terminal'] = True
        state_dir = root / case
        state_dir.mkdir()
        (state_dir / 'state.json').write_text(json.dumps(fixture, indent=2) + '\n')
        cmd = [args.dagu, 'start', '--recursive-output', '--run-id', case, str(HERE / 'dags/controller.yaml'), '--', f'state_dir={state_dir}', f'poc_dir={HERE}']
        proc = subprocess.run(cmd, env=env, text=True, capture_output=True, timeout=30)
        (root / (case + '.stdout.log')).write_text(proc.stdout)
        (root / (case + '.stderr.log')).write_text(proc.stderr)
        result = json.loads((state_dir / 'state.json').read_text())
        queries = [(e['route'], e['scope']) for e in result['trace'] if e['operation'] == 'query-controller']
        members = [(e['scope'], e['member']) for e in result['trace'] if e['operation'] == 'member']
        expected = {'mixed': ([('process_scope', 'B'), ('blocked', 'none')], [('B', 'B1')]),
                    'blocked': ([('blocked', 'none')], []), 'empty': ([('empty', 'none')], []),
                    'terminal': ([('terminal', 'none')], [])}[case]
        outcomes[case] = {'command': cmd, 'exit': proc.returncode, 'queries': queries, 'members': members,
                          'bid_complete': result['bid_complete'], 'passed': proc.returncode == 0 and (queries, members) == expected and result['bid_complete'] is False}
    report = {'probe': 'readiness-convergence', 'dagu_version': version, 'outcomes': outcomes,
              'verdict': 'PASS' if all(x['passed'] for x in outcomes.values()) else 'FAIL',
              'scope': 'partial POC-03: synthetic blocked flags and terminal state; no authority, blocker ownership or deadline handling'}
    (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
    print('Evidence:', root)
    return 0 if report['verdict'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())

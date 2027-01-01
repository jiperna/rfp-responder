#!/usr/bin/env python3
"""Run the nested-loop probe against a locally installed, pinned Dagu."""
import argparse
import json
import os
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
VERSION = '2.32.1'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dagu', default='dagu', help='path to Dagu 2.32.1')
    parser.add_argument('--runs-dir', type=Path, default=HERE / '.runs')
    args = parser.parse_args()
    version = subprocess.run([args.dagu, 'version'], check=True, text=True, capture_output=True).stdout.strip()
    if version != VERSION:
        parser.error(f'expected Dagu {VERSION}, got {version!r}')
    run_dir = (args.runs_dir / uuid.uuid4().hex).resolve()
    state_dir = run_dir / 'state'
    state_dir.mkdir(parents=True)
    shutil.copyfile(HERE / 'fixture.json', state_dir / 'state.json')
    env = dict(os.environ, DAGU_HOME=str(run_dir / 'dagu-home'))
    cmd = [args.dagu, 'start', '--recursive-output', str(HERE / 'dags/controller.yaml'), '--',
           f'state_dir={state_dir}', f'poc_dir={HERE}']
    result = subprocess.run(cmd, env=env, text=True, capture_output=True)
    (run_dir / 'runtime.stdout.log').write_text(result.stdout)
    (run_dir / 'runtime.stderr.log').write_text(result.stderr)
    state = json.loads((state_dir / 'state.json').read_text())
    trace = state['trace']
    query = [(e['route'], e['scope']) for e in trace if e['operation'] == 'query-controller']
    members = [(e['scope'], e['member'], e['generation']) for e in trace if e['operation'] == 'member']
    acks = [(e['scope'], e['generation']) for e in trace if e['operation'] == 'ack']
    checks = {
        'dagu_succeeded': result.returncode == 0,
        'fresh_fifo_reopen_then_empty': query == [('process_scope', 'A'), ('process_scope', 'B'), ('process_scope', 'A'), ('process_scope', 'C'), ('empty', 'none')],
        'members_revisited_on_new_generation': members == [('A', 'A1', 1), ('A', 'A2', 1), ('B', 'B1', 1), ('A', 'A1', 2), ('A', 'A2', 2), ('C', 'C1', 2)],
        'single_ack_per_scope_generation': acks == [('A', 1), ('B', 1), ('A', 2), ('C', 2)],
        'distinct_child_run_ids': len({e['run'] for e in trace}) == len(trace) and all(e['run'] != 'unknown' for e in trace),
    }
    report = {'probe': 'nested-loop-reopen', 'dagu_version': version, 'command': cmd,
              'returncode': result.returncode, 'checks': checks,
              'verdict': 'PASS' if all(checks.values()) else 'FAIL',
              'scope': 'one partial POC-02 probe; not a POC-02 sign-off'}
    (run_dir / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
    print(f'Evidence: {run_dir}')
    return 0 if all(checks.values()) else 1


if __name__ == '__main__':
    sys.exit(main())

#!/usr/bin/env python3
"""Run, inject one synthetic amendment, and explicitly re-enter the same Dagu worklist."""
import argparse
import json
import os
import shutil
import subprocess
import uuid
from pathlib import Path
from wire import atomic_json

HERE = Path(__file__).resolve().parent


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--dagu', default='dagu')
    p.add_argument('--runs-dir', type=Path, default=HERE / '.runs')
    args = p.parse_args()
    version = subprocess.run([args.dagu, 'version'], check=True, capture_output=True, text=True).stdout.strip()
    if version != '2.32.1':
        p.error('requires Dagu 2.32.1')
    root = (args.runs_dir / ('reentry-' + uuid.uuid4().hex)).resolve()
    state_dir = root / 'state'
    state_dir.mkdir(parents=True)
    shutil.copyfile(HERE / 'fixture.json', state_dir / 'state.json')
    env = dict(os.environ, DAGU_HOME=str(root / 'home'), DAGU_SKIP_EXAMPLES='true')
    commands = []
    def run(run_id):
        cmd = [args.dagu, 'start', '--recursive-output', '--run-id', run_id, str(HERE / 'dags/controller.yaml'), '--', f'state_dir={state_dir}', f'poc_dir={HERE}']
        commands.append(cmd)
        proc = subprocess.run(cmd, env=env, text=True, capture_output=True)
        (root / (run_id + '.stdout.log')).write_text(proc.stdout)
        (root / (run_id + '.stderr.log')).write_text(proc.stderr)
        return proc.returncode
    first_exit = run('initial')
    state = json.loads((state_dir / 'state.json').read_text())
    (root / 'before-amendment.json').write_text(json.dumps(state, indent=2) + '\n')
    trace_start = len(state['trace'])
    c = next(scope for scope in state['scopes'] if scope['id'] == 'C')
    c['generation'] += 1
    atomic_json(state_dir / 'state.json', state)
    (root / 'amendment.json').write_text(json.dumps({'change_id': 'CHANGE-C', 'scope': 'C', 'new_generation': c['generation'], 'actor': 'synthetic-operator'}, indent=2) + '\n')
    second_exit = run('reentry')
    final = json.loads((state_dir / 'state.json').read_text())
    events = final['trace'][trace_start:]
    query = [(x['route'], x['scope']) for x in events if x['operation'] == 'query-controller']
    members = [(x['scope'], x['member'], x['generation']) for x in events if x['operation'] == 'member']
    checks = {'both_runs_succeeded': first_exit == second_exit == 0,
              'only_changed_scope_reentered': query == [('process_scope', 'C'), ('empty', 'none')],
              'changed_member_revisited': members == [('C', 'C1', 3)],
              'one_ack': [(x['scope'], x['generation']) for x in events if x['operation'] == 'ack'] == [('C', 3)]}
    report = {'probe': 'manual-reentry', 'dagu_version': version, 'commands': commands, 'checks': checks,
              'verdict': 'PASS' if all(checks.values()) else 'FAIL',
              'scope': 'partial POC-06/12: synthetic operator and amendment, no authority, estimates or scenario activation'}
    (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
    print('Evidence:', root)
    return 0 if all(checks.values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())

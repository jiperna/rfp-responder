#!/usr/bin/env python3
"""Run the synthetic amendment, worklist re-entry and scenario sequence in Dagu."""
import argparse
import json
import os
import shutil
import subprocess
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--dagu', default='dagu')
    p.add_argument('--runs-dir', type=Path, default=HERE / '.runs')
    args = p.parse_args()
    version = subprocess.run([args.dagu, 'version'], check=True, capture_output=True, text=True).stdout.strip()
    if version != '2.32.1':
        p.error('requires Dagu 2.32.1')
    root = (args.runs_dir / ('amendment-' + uuid.uuid4().hex)).resolve()
    state = root / 'state'
    dags = root / 'home' / 'dags'
    state.mkdir(parents=True)
    dags.mkdir(parents=True)
    shutil.copyfile(HERE / 'fixture.json', state / 'state.json')
    shutil.copyfile(HERE / 'dags/controller.yaml', dags / 'controller.yaml')
    shutil.copyfile(HERE / 'dags/poc-amendment.yaml', dags / 'poc-amendment.yaml')
    env = dict(os.environ, DAGU_HOME=str(root / 'home'), DAGU_SKIP_EXAMPLES='true')
    cmd = [args.dagu, 'start', '--recursive-output', '--run-id', 'amendment', str(dags / 'poc-amendment.yaml'), '--', f'poc_dir={HERE}', f'state_dir={state}']
    proc = subprocess.run(cmd, env=env, text=True, capture_output=True, timeout=120)
    (root / 'runtime.stdout.log').write_text(proc.stdout)
    (root / 'runtime.stderr.log').write_text(proc.stderr)
    commercial = json.loads((state / 'commercial.json').read_text()) if (state / 'commercial.json').exists() else {}
    worklist = json.loads((state / 'state.json').read_text())
    events = worklist['trace'][commercial.get('before_reentry_trace_length', len(worklist['trace'])):]
    query = [(e['route'], e['scope']) for e in events if e['operation'] == 'query-controller']
    members = [(e['scope'], e['member'], e['generation']) for e in events if e['operation'] == 'member']
    scenarios = commercial.get('scenarios', [])
    trace = [(x['operation'], x['phase']) for x in commercial.get('trace', [])]
    checks = {'dagu_succeeded': proc.returncode == 0,
              'only_changed_scope_reentered': query == [('process_scope', 'C'), ('empty', 'none')] and members == [('C', 'C1', 3)],
              'ordered_scenario_and_activation': trace == [('initialize', 1), ('calculate', 1), ('publish', 1), ('activate', 1), ('amend', 2), ('calculate', 2), ('publish', 2), ('activate', 2), ('controls', 2)],
              'shared_work_counted_once': len(scenarios) == 2 and scenarios[0]['cost'] == '15000' and scenarios[1]['cost'] == '18000' and scenarios[1]['wp_ids'] == ['WP-INTEGRATION', 'WP-RELEASE'] and scenarios[1]['wp_refs'] == ['WP-INTEGRATION@2', 'WP-RELEASE@1'],
              'unbounded_never_unconditional': len(scenarios) == 2 and all(s['eligibility'] == 'conditional_only' and s['unconditional_offer'] is False for s in scenarios),
              'narrative_waits_for_revised_publication': len(commercial.get('trace', [])) > 8 and commercial['trace'][4]['narrative']['state'] == 'blocked' and commercial['trace'][6]['narrative']['state'] == 'blocked' and commercial.get('narrative') == {'state': 'conditional_draft', 'scenario_revision': 2},
              'accepted_bounds_and_no_bid_controls': commercial.get('accepted_boundary_control', {}).get('eligibility') == 'qualified_candidate' and commercial.get('no_bid', {}).get('decision') == 'no_bid'}
    report = {'probe': 'amendment-and-scenario', 'dagu_version': version, 'command': cmd, 'checks': checks,
              'verdict': 'PASS' if all(checks.values()) else 'FAIL',
              'scope': 'partial POC-12: synthetic decisions and estimates; no real client acceptance or integrated protected writer'}
    (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
    print('Evidence:', root)
    return 0 if all(checks.values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())

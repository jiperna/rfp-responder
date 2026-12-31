#!/usr/bin/env python3
"""Probe Dagu repeat status propagation, root retry, and independent work."""
import argparse
import json
import os
import re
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
    root = (args.runs_dir / ('repeat-statuses-' + uuid.uuid4().hex)).resolve()
    root.mkdir(parents=True)
    env = dict(os.environ, DAGU_HOME=str(root / 'home'), DAGU_SKIP_EXAMPLES='true')
    outcomes = {}
    def run(case, filename, token=False):
        state = root / case
        state.mkdir()
        cmd = [args.dagu, 'start', '--recursive-output', '--run-id', case, str(HERE / 'dags' / filename), '--', f'state_dir={state}']
        if token:
            cmd.append('token=generation-7')
        proc = subprocess.run(cmd, env=env, text=True, capture_output=True, timeout=30)
        (root / (case + '.stdout.log')).write_text(proc.stdout)
        (root / (case + '.stderr.log')).write_text(proc.stderr)
        return state, cmd, proc
    state, command, first = run('retry', 'poc-repeat-retry.yaml', True)
    absent_before_retry = not (state / 'continued').exists()
    retry_cmd = [args.dagu, 'retry', '--run-id', 'retry', str(HERE / 'dags/poc-repeat-retry.yaml')]
    retry = subprocess.run(retry_cmd, env=env, text=True, capture_output=True, timeout=30)
    (root / 'retry-again.stdout.log').write_text(retry.stdout)
    (root / 'retry-again.stderr.log').write_text(retry.stderr)
    first_id = re.search(r'sub-dag=retry-child sub-run-id=(\S+)', first.stderr)
    retry_id = re.search(r'sub-dag=retry-child sub-run-id=(\S+)', retry.stderr)
    def lines(name):
        path = state / name
        return path.read_text().splitlines() if path.exists() else []
    outcomes['retry'] = {'start': command, 'retry': retry_cmd, 'first_exit': first.returncode, 'retry_exit': retry.returncode,
                         'child_id_first': first_id.group(1) if first_id else None, 'child_id_retry': retry_id.group(1) if retry_id else None,
                         'prior': lines('prior'), 'attempts': lines('attempts'), 'continued': lines('continued'), 'token': lines('token'),
                         'absent_before_retry': absent_before_retry}
    partial_state, partial_cmd, partial = run('partial', 'poc-repeat-partial.yaml')
    guarded_state, guarded_cmd, guarded = run('partial-guard', 'poc-repeat-partial-guard.yaml')
    outcomes['partial'] = {'command': partial_cmd, 'exit': partial.returncode,
                           'partial_reported': 'Partially Succeeded' in partial.stdout,
                           'continued': (partial_state / 'continued').exists()}
    outcomes['partial_guard'] = {'command': guarded_cmd, 'exit': guarded.returncode,
                                 'partial_child_seen': 'partially_succeeded' in guarded.stdout,
                                 'continued': (guarded_state / 'continued').exists()}
    validated_state, validated_cmd, validated = run('validated', 'poc-repeat-validated.yaml')
    outcomes['validated'] = {'command': validated_cmd, 'exit': validated.returncode,
                             'calls': (validated_state / 'calls').read_text().splitlines() if (validated_state / 'calls').exists() else [],
                             'continued': (validated_state / 'continued').exists()}
    concurrent_state, concurrent_cmd, concurrent = run('concurrent', 'poc-repeat-concurrent.yaml')
    outcomes['concurrent'] = {'command': concurrent_cmd, 'exit': concurrent.returncode,
                              'independent': (concurrent_state / 'independent').read_text().strip() if (concurrent_state / 'independent').exists() else None,
                              'dependent': (concurrent_state / 'dependent').exists()}
    r = outcomes['retry']
    checks = {
        'failed_child_requires_explicit_retry': r['first_exit'] != 0 and r['absent_before_retry'] and r['retry_exit'] == 0,
        'retry_preserves_child_identity_and_completed_step': bool(r['child_id_first']) and r['child_id_first'] == r['child_id_retry'] and r['prior'] == ['once'] and r['attempts'] == ['attempt', 'attempt'],
        'retry_keeps_parameters_and_continues_once': r['token'] == ['generation-7'] and r['continued'] == ['continued'],
        'partial_without_post_guard_advances': outcomes['partial']['partial_reported'] and outcomes['partial']['continued'],
        'post_guard_blocks_partial': outcomes['partial_guard']['exit'] != 0 and outcomes['partial_guard']['partial_child_seen'] and not outcomes['partial_guard']['continued'],
        'invalid_control_rejected_without_repeat': outcomes['validated']['exit'] != 0 and outcomes['validated']['calls'] == ['attempt'] and not outcomes['validated']['continued'],
        'independent_branch_finishes_after_failure': outcomes['concurrent']['exit'] != 0 and outcomes['concurrent']['independent'] == 'independent' and not outcomes['concurrent']['dependent'],
    }
    report = {'probe': 'repeat-statuses-retry', 'dagu_version': version, 'outcomes': outcomes, 'checks': checks,
              'verdict': 'PASS' if all(checks.values()) else 'FAIL',
              'scope': 'synthetic local steps; no distributed worker, real authority, concurrent writer or power-loss claim'}
    (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
    print('Evidence:', root)
    return 0 if all(checks.values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())

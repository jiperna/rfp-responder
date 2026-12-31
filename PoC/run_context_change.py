#!/usr/bin/env python3
"""Probe a synthetic exact-link correction and reviewed baseline refresh in Dagu."""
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
    version = subprocess.run([args.dagu, 'version'], check=True, capture_output=True, text=True).stdout.strip()
    if version != '2.32.1':
        p.error('requires Dagu 2.32.1')
    root = (args.runs_dir / ('context-change-' + uuid.uuid4().hex)).resolve()
    state, dags = root / 'state', root / 'home' / 'dags'
    state.mkdir(parents=True)
    dags.mkdir(parents=True)
    for name in ('poc-context.yaml', 'poc-context-change.yaml'):
        shutil.copyfile(HERE / 'dags' / name, dags / name)
    env = dict(os.environ, DAGU_HOME=str(root / 'home'), DAGU_SKIP_EXAMPLES='true')
    cmd = [args.dagu, 'start', '--recursive-output', '--run-id', 'context-change', str(dags / 'poc-context-change.yaml'), '--', f'poc_dir={HERE}', f'state_dir={state}']
    proc = subprocess.run(cmd, env=env, text=True, capture_output=True, timeout=60)
    (root / 'runtime.stdout.log').write_text(proc.stdout)
    (root / 'runtime.stderr.log').write_text(proc.stderr)
    actual = json.loads((state / 'context.json').read_text()) if (state / 'context.json').exists() else {}
    ops = [e['operation'] for e in actual.get('trace', [])]
    manifests = actual.get('manifests', [])
    checks = {'dagu_succeeded': proc.returncode == 0,
              'staged_approved_applied_in_order': all(x in ops for x in ('stage-correction', 'synthetic-approve-correction', 'apply-correction')) and ops.index('stage-correction') < ops.index('synthetic-approve-correction') < ops.index('apply-correction'),
              'exact_check_hit_changed_evidence_miss': actual.get('cache_observation') == {'prior_hit': True, 'changed_hit': False},
              'refresh_check_then_review_then_publish': all(x in ops for x in ('refresh-synthesis', 'refresh-check', 'synthetic-review-refresh', 'publish-refresh', 'revisit-Q2')) and ops.index('refresh-synthesis') < ops.index('refresh-check') < ops.index('synthetic-review-refresh') < ops.index('publish-refresh') < ops.index('revisit-Q2'),
              'exact_link_and_new_baseline_used': len(manifests) == 3 and manifests[-1]['baseline_ref'] == {'id': 'BC-MIG', 'revision': 2} and manifests[-1]['fragments'][0] == {'id': 'F-UNKNOWN', 'anchor': 'annex.md#unknown'},
              'one_initial_and_one_refresh_check': ops.count('adversarial-check') == ops.count('refresh-check') == 1}
    report = {'probe': 'context-correction-refresh', 'dagu_version': version, 'command': cmd, 'checks': checks,
              'verdict': 'PASS' if all(checks.values()) else 'FAIL',
              'scope': 'partial POC-04: synthetic approvals and checks; cache is in fixture state, no real human gate or foundation-consumer flow'}
    (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
    print('Evidence:', root)
    return 0 if all(checks.values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())

#!/usr/bin/env python3
import argparse
import json
import os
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
    root = (args.runs_dir / ('context-' + uuid.uuid4().hex)).resolve()
    state = root / 'state'
    state.mkdir(parents=True)
    env = dict(os.environ, DAGU_HOME=str(root / 'home'), DAGU_SKIP_EXAMPLES='true')
    cmd = [args.dagu, 'start', '--run-id', 'context-probe', str(HERE / 'dags/poc-context.yaml'), '--', f'poc_dir={HERE}', f'state_dir={state}']
    proc = subprocess.run(cmd, env=env, text=True, capture_output=True)
    (root / 'runtime.stdout.log').write_text(proc.stdout)
    (root / 'runtime.stderr.log').write_text(proc.stderr)
    actual = json.loads((state / 'context.json').read_text()) if (state / 'context.json').exists() else {}
    ops = [e['operation'] for e in actual.get('trace', [])]
    manifests = actual.get('manifests', [])
    checks = {'dagu_succeeded': proc.returncode == 0,
              'ordered_operations': ops == ['primary', 'supporting', 'synthesize', 'adversarial-check', 'synthetic-review', 'publish', 'Q1', 'Q2'],
              'baseline_excludes_unselected_fragment': [f['id'] for f in actual.get('baseline_evidence', [])] == ['F-RFP', 'F-ANNEX'],
              'one_check_two_members': ops.count('adversarial-check') == 1 and len(manifests) == 2,
              'same_baseline_different_manifests': len(manifests) == 2 and manifests[0]['baseline_ref'] == manifests[1]['baseline_ref'] and manifests[0] != manifests[1],
              'exact_anchor_and_unclassified': len(manifests) == 2 and manifests[0]['fragments'][0]['anchor'] == 'annex.md#interfaces' and manifests[0]['unclassified'] == [] and manifests[0]['retained_unclassified'] == ['F-UNKNOWN']}
    report = {'probe': 'context-baseline-reuse', 'dagu_version': version, 'command': cmd, 'checks': checks,
              'verdict': 'PASS' if all(checks.values()) else 'FAIL',
              'scope': 'partial POC-04: synthetic model and review; no real human gate, cache persistence, impact workflow or foundation-consumer flow'}
    (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
    print('Evidence:', root)
    return 0 if all(checks.values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())

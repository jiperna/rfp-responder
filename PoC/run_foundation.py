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
    root = (args.runs_dir / ('foundation-' + uuid.uuid4().hex)).resolve()
    state = root / 'state'
    state.mkdir(parents=True)
    env = dict(os.environ, DAGU_HOME=str(root / 'home'), DAGU_SKIP_EXAMPLES='true')
    cmd = [args.dagu, 'start', '--recursive-output', '--run-id', 'foundation', str(HERE / 'dags/poc-foundation.yaml'), '--', f'poc_dir={HERE}', f'state_dir={state}']
    proc = subprocess.run(cmd, env=env, text=True, capture_output=True)
    (root / 'runtime.stdout.log').write_text(proc.stdout)
    (root / 'runtime.stderr.log').write_text(proc.stderr)
    data = json.loads((state / 'foundation.json').read_text()) if (state / 'foundation.json').exists() else {}
    trace = data.get('trace', [])
    initial = next((e for e in trace if e['operation'] == 'bind-consumer'), {})
    stale = next((e for e in trace if e['operation'] == 'publish-consumer' and e['status'] == 'stale_input'), {})
    published = data.get('consumer_published') or {}
    checks = {'dagu_succeeded': proc.returncode == 0,
              'consumer_bound_while_producer_open': initial.get('producer_open') is True and (initial.get('candidate') or {}).get('upstream') == {'id': 'BC-P', 'revision': 1},
              'deduplicated_with_provenance': (initial.get('candidate') or {}).get('sources') == ['SRC-P', 'SRC-SHARED', 'SRC-C'] and (initial.get('candidate') or {}).get('provenance', {}).get('SRC-SHARED') == ['upstream', 'local'],
              'stale_publication_refused': stale.get('published') is None and stale.get('status') == 'stale_input',
              'independent_work_continued': data.get('independent_done') is True,
              'rebound_to_current_revision': published.get('upstream') == {'id': 'BC-P', 'revision': 2} and published.get('sources') == ['SRC-P-NEW', 'SRC-SHARED', 'SRC-C']}
    report = {'probe': 'foundation-consumer', 'dagu_version': version, 'command': cmd, 'checks': checks,
              'verdict': 'PASS' if all(checks.values()) else 'FAIL',
              'scope': 'partial POC-04: synthetic baseline states, no actual human review or integrated impact worklist'}
    (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
    print('Evidence:', root)
    return 0 if all(checks.values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())

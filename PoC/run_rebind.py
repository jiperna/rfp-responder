#!/usr/bin/env python3
import argparse
import json
import os
import subprocess
import uuid
from pathlib import Path
from ledger import Ledger

HERE = Path(__file__).resolve().parent


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--dagu', default='dagu')
    p.add_argument('--runs-dir', type=Path, default=HERE / '.runs')
    args = p.parse_args()
    version = subprocess.run([args.dagu, 'version'], check=True, capture_output=True, text=True).stdout.strip()
    if version != '2.32.1':
        p.error('requires Dagu 2.32.1')
    root = (args.runs_dir / ('rebind-' + uuid.uuid4().hex)).resolve()
    state = root / 'state'
    state.mkdir(parents=True)
    env = dict(os.environ, DAGU_HOME=str(root / 'home'), DAGU_SKIP_EXAMPLES='true')
    cmd = [args.dagu, 'start', '--recursive-output', '--run-id', 'rebind', str(HERE / 'dags/poc-rebind.yaml'), '--', f'poc_dir={HERE}', f'state_dir={state}']
    proc = subprocess.run(cmd, env=env, text=True, capture_output=True)
    (root / 'runtime.stdout.log').write_text(proc.stdout)
    (root / 'runtime.stderr.log').write_text(proc.stderr)
    def read(name):
        path = state / name
        return json.loads(path.read_text()) if path.exists() else {}
    stale, rebound = read('stale-result.json'), read('rebound-result.json')
    old_request, new_request = read('stale-request.json'), read('rebound-request.json')
    calls = (state / 'model-calls').read_text().splitlines() if (state / 'model-calls').exists() else []
    store = Ledger(state / 'ledger')
    receipts = store.db.execute('SELECT key FROM receipts ORDER BY key').fetchall()
    store.close()
    checks = {'dagu_succeeded': proc.returncode == 0,
              'stale_yielded_rebind': stale == {'status': 'stale_input', 'next_action': 'rebind_required', 'attempt': 'A1'},
              'new_attempt_and_key': old_request.get('attempt') == 'A1' and new_request.get('attempt') == 'A2' and old_request.get('key') != new_request.get('key') and old_request.get('base') != new_request.get('base'),
              'only_rebound_model_call': calls == ['A2'],
              'no_stale_receipt': receipts == [('K2',), ('prior',)] and rebound.get('status') == 'success'}
    report = {'probe': 'stale-rebind', 'dagu_version': version, 'command': cmd, 'checks': checks,
              'verdict': 'PASS' if all(checks.values()) else 'FAIL',
              'scope': 'partial POC-07: simulated model and single-writer fixture; no semantic correction or true concurrent stale race'}
    (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
    print('Evidence:', root)
    return 0 if all(checks.values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())

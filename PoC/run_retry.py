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
    p.add_argument('--fault', choices=['intent', 'pointer', 'index', 'after_receipt'], default='index')
    p.add_argument('--runs-dir', type=Path, default=HERE / '.runs')
    args = p.parse_args()
    version = subprocess.run([args.dagu, 'version'], check=True, capture_output=True, text=True).stdout.strip()
    if version != '2.32.1':
        p.error('requires Dagu 2.32.1')
    root = (args.runs_dir / ('retry-' + uuid.uuid4().hex)).resolve()
    state = root / 'state'
    store = Ledger(state)
    assert store.admit('controller') == 1
    store.close()
    env = dict(os.environ, DAGU_HOME=str(root / 'home'), DAGU_SKIP_EXAMPLES='true')
    cmd = [args.dagu, 'start', '--recursive-output', '--run-id', 'retry-probe', str(HERE / 'dags/poc-retry.yaml'), '--', f'poc_dir={HERE}', f'state_dir={state}', f'fault={args.fault}']
    result = subprocess.run(cmd, env=env, text=True, capture_output=True)
    (root / 'runtime.stdout.log').write_text(result.stdout)
    (root / 'runtime.stderr.log').write_text(result.stderr)
    store = Ledger(state)
    pointer = store.get('pointer')
    receipts = store.db.execute('SELECT key,request_digest,snapshot FROM receipts').fetchall()
    try:
        visible = store.read_current(pointer) == {'answer': 'synthetic'}
    except Exception:
        visible = False
    checks = {'dagu_succeeded': result.returncode == 0, 'fault_triggered': (state / 'fault-injected').exists() and (state / 'fault-injected').read_text().strip() == args.fault,
              'model_called_once': (state / 'model-calls').read_text().splitlines() == ['simulated invocation'],
              'one_receipt': len(receipts) == 1 and receipts[0][2] == pointer,
              'index_and_snapshot_visible': visible,
              'dagu_reports_retry': 'Step execution failed; retrying' in result.stderr and 'exit-code=75' in result.stderr}
    report = {'probe': 'retry-after-' + args.fault, 'fault': args.fault, 'dagu_version': version, 'command': cmd, 'checks': checks,
              'pointer': pointer, 'receipts': receipts,
              'verdict': 'PASS' if all(checks.values()) else 'FAIL',
              'scope': 'partial POC-07/14; single-writer fixture, simulated model, not production durability or access isolation'}
    store.close()
    (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
    print('Evidence:', root)
    return 0 if all(checks.values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())

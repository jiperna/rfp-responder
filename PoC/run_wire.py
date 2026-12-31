#!/usr/bin/env python3
"""Exercise the wire handoff and a rejected request in real Dagu runs."""
import argparse
import json
import os
import re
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
    root = (args.runs_dir / ('wire-' + uuid.uuid4().hex)).resolve()
    root.mkdir(parents=True)
    env = dict(os.environ, DAGU_HOME=str(root / 'dagu-home'))
    checks = {}
    for case in ('valid', 'invalid'):
        req = json.loads((HERE / 'wire-request.json').read_text())
        if case == 'invalid':
            req['controller_epoch'] = 0
        request, result = root / (case + '-request.json'), root / (case + '-result.json')
        request.write_text(json.dumps(req, indent=2) + '\n')
        cmd = [args.dagu, 'start', '--recursive-output', '--run-id', 'wire-' + case,
               str(HERE / 'dags/wire.yaml'), '--', f'poc_dir={HERE}', f'request={request}', f'result={result}']
        proc = subprocess.run(cmd, env=env, text=True, capture_output=True)
        (root / (case + '.stdout.log')).write_text(proc.stdout)
        (root / (case + '.stderr.log')).write_text(proc.stderr)
        checks[case] = {'command': cmd, 'exit_code': proc.returncode,
                        'passed': (proc.returncode == 0 and result.exists()) if case == 'valid' else (proc.returncode != 0 and not result.exists())}
    request = root / 'child-request.json'
    result = root / 'child-result.json'
    cmd = [args.dagu, 'start', '--recursive-output', '--run-id', 'wire-child-root',
           str(HERE / 'dags/poc-wire-child.yaml'), '--', f'poc_dir={HERE}', f'request={request}', f'result={result}']
    proc = subprocess.run(cmd, env=env, text=True, capture_output=True)
    (root / 'child.stdout.log').write_text(proc.stdout)
    (root / 'child.stderr.log').write_text(proc.stderr)
    actual = json.loads(request.read_text()) if request.exists() else {}
    child_log = re.search(r'sub-dag=wire-child sub-run-id=(\S+).*?dag=wire-child run-id=(\S+).*?attempt-id=(\S+)', proc.stderr)
    checks['actual_identity'] = {'command': cmd, 'exit_code': proc.returncode,
        'passed': bool(proc.returncode == 0 and result.exists() and child_log and actual.get('dagu_run_id') == 'wire-child-root'
                       and actual.get('child_run_id') == child_log.group(1) == child_log.group(2)
                       and actual.get('attempt_id') == child_log.group(3))}
    report = {'probe': 'wire-handoff', 'dagu_version': version, 'checks': checks,
              'verdict': 'PASS' if all(c['passed'] for c in checks.values()) else 'FAIL',
              'scope': 'partial POC-01: actual root/child/attempt IDs bound; full operation schemas and failure paths remain'}
    (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
    print('Evidence:', root)
    return 0 if report['verdict'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())

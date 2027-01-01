#!/usr/bin/env python3
"""Exercise approval, rejection and cancellation within a repeated child."""
import argparse
import json
import os
import re
import shutil
import socket
import subprocess
import time
import urllib.error
import urllib.request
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
    root = (args.runs_dir / ('repeat-review-' + uuid.uuid4().hex)).resolve()
    dags = root / 'home' / 'dags'
    dags.mkdir(parents=True)
    shutil.copyfile(HERE / 'dags/poc-repeat-review.yaml', dags / 'poc-repeat-review.yaml')
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    env = dict(os.environ, DAGU_HOME=str(root / 'home'), DAGU_SCHEDULER_PORT='0', DAGU_SKIP_EXAMPLES='true', DAGU_AUTH_MODE='none')
    server_cmd = [args.dagu, 'server', '--host', '127.0.0.1', '--port', str(port), '--dags', str(dags)]
    scheduler_cmd = [args.dagu, 'scheduler', '--dags', str(dags)]
    procs = []
    base = f'http://127.0.0.1:{port}/api/v1'
    with (root / 'server.log').open('w') as serverlog, (root / 'scheduler.log').open('w') as schedlog:
        try:
            procs.append(subprocess.Popen(scheduler_cmd, env=env, stdout=schedlog, stderr=subprocess.STDOUT))
            procs.append(subprocess.Popen(server_cmd, env=env, stdout=serverlog, stderr=subprocess.STDOUT))
            for _ in range(50):
                try:
                    with urllib.request.urlopen(base + '/health', timeout=1):
                        break
                except urllib.error.HTTPError:
                    break
                except urllib.error.URLError:
                    time.sleep(.1)
            outcomes = {}
            for case in ('approve', 'reject', 'cancel'):
                state = root / case
                state.mkdir()
                start = [args.dagu, 'start', '--recursive-output', '--run-id', case, str(dags / 'poc-repeat-review.yaml'), '--', f'state_dir={state}', 'token=generation-7']
                proc = subprocess.run(start, env=env, text=True, capture_output=True, timeout=30)
                (root / (case + '.stdout.log')).write_text(proc.stdout)
                (root / (case + '.stderr.log')).write_text(proc.stderr)
                match = re.search(r'sub-dag=review-child sub-run-id=(\S+)', proc.stderr)
                if not match:
                    raise RuntimeError(f'{case}: child ID not found')
                child = match.group(1)
                status_cmd = [args.dagu, 'status', '--run-id', case, '-f', 'json', 'poc-repeat-review']
                child_cmd = [args.dagu, 'status', '--run-id', case, '--sub-run-id', child, '-f', 'json', 'poc-repeat-review']
                def read(cmd):
                    result = subprocess.run(cmd, env=env, text=True, capture_output=True)
                    return json.loads(result.stdout) if result.returncode == 0 else None
                before, child_before = read(status_cmd), read(child_cmd)
                before_marker = (state / 'continued').exists()
                if case == 'cancel':
                    decision = subprocess.run([args.dagu, 'stop', '--run-id', case, 'poc-repeat-review'], env=env, text=True, capture_output=True, timeout=20)
                    decision_status = decision.returncode
                else:
                    endpoint = f'{base}/dag-runs/poc-repeat-review/{case}/sub-dag-runs/{child}/steps/review/{case}'
                    payload = {'reason': 'synthetic rejection'} if case == 'reject' else {}
                    req = urllib.request.Request(endpoint, data=json.dumps(payload).encode(), headers={'Content-Type': 'application/json'}, method='POST')
                    with urllib.request.urlopen(req, timeout=5) as response:
                        decision_status = response.status
                after = None
                deadline = time.monotonic() + 20
                while time.monotonic() < deadline:
                    after = read(status_cmd)
                    if after and after['status'] in {'succeeded', 'failed', 'aborted', 'rejected', 'partially_succeeded'}:
                        break
                    time.sleep(.2)
                child_after = read(child_cmd)
                outcomes[case] = {'start': start, 'start_exit': proc.returncode, 'child_id': child,
                                  'parent_before': before, 'child_before': child_before, 'decision_status': decision_status,
                                  'parent_after': after, 'child_after': child_after, 'marker_before': before_marker,
                                  'continued': (state / 'continued').read_text().splitlines() if (state / 'continued').exists() else [],
                                  'token': (state / 'token').read_text().strip() if (state / 'token').exists() else None}
            a, r, c = outcomes['approve'], outcomes['reject'], outcomes['cancel']
            checks = {
                'all_wait_before_decision': all(x['parent_before']['status'] == 'waiting' and x['child_before']['status'] == 'waiting' and not x['marker_before'] for x in outcomes.values()),
                'approved_resumes_once_with_parameter': a['parent_after']['status'] == 'succeeded' and a['child_after']['status'] == 'succeeded' and a['continued'] == ['continued'] and a['token'] == 'generation-7',
                'rejected_does_not_continue': r['parent_after']['status'] in {'failed', 'rejected', 'aborted'} and r['child_after']['status'] == 'rejected' and not r['continued'],
                'cancel_does_not_continue': c['parent_after']['status'] == 'aborted' and not c['continued'],
            }
            report = {'probe': 'repeat-review', 'dagu_version': version, 'outcomes': outcomes, 'checks': checks,
                      'verdict': 'PASS' if all(checks.values()) else 'FAIL',
                      'scope': 'synthetic approval API; no actual human authority, changed base or distributed worker'}
            (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
            print(json.dumps(report, indent=2))
            print('Evidence:', root)
            return 0 if all(checks.values()) else 1
        finally:
            for proc in reversed(procs):
                proc.terminate()
            for proc in reversed(procs):
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()


if __name__ == '__main__':
    raise SystemExit(main())

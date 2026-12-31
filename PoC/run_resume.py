#!/usr/bin/env python3
"""Probe nested Dagu parameter persistence after a synthetic approval resume."""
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
    p = argparse.ArgumentParser()
    p.add_argument('--dagu', default='dagu')
    p.add_argument('--runs-dir', type=Path, default=HERE / '.runs')
    args = p.parse_args()
    version = subprocess.run([args.dagu, 'version'], check=True, capture_output=True, text=True).stdout.strip()
    if version != '2.32.1':
        p.error('requires Dagu 2.32.1')
    root = (args.runs_dir / ('resume-' + uuid.uuid4().hex)).resolve()
    dags = root / 'home' / 'dags'
    dags.mkdir(parents=True)
    shutil.copyfile(HERE / 'dags/poc-resume.yaml', dags / 'poc-resume.yaml')
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    env = dict(os.environ, DAGU_HOME=str(root / 'home'), DAGU_SCHEDULER_PORT='0', DAGU_SKIP_EXAMPLES='true', DAGU_AUTH_MODE='none')
    server = [args.dagu, 'server', '--host', '127.0.0.1', '--port', str(port), '--dags', str(dags)]
    scheduler = [args.dagu, 'scheduler', '--dags', str(dags)]
    marker = root / 'after.txt'
    start = [args.dagu, 'start', '--recursive-output', '--run-id', 'resume-root', str(dags / 'poc-resume.yaml'), '--', f'marker={marker}', 'token=scope-generation-7']
    procs = []
    with (root / 'server.log').open('w') as serverlog, (root / 'scheduler.log').open('w') as schedlog:
        try:
            procs.append(subprocess.Popen(scheduler, env=env, stdout=schedlog, stderr=subprocess.STDOUT))
            procs.append(subprocess.Popen(server, env=env, stdout=serverlog, stderr=subprocess.STDOUT))
            base = f'http://127.0.0.1:{port}/api/v1'
            for i in range(50):
                try:
                    with urllib.request.urlopen(base + '/health', timeout=1):
                        break
                except urllib.error.HTTPError:
                    break
                except urllib.error.URLError:
                    time.sleep(.1)
            result = subprocess.run(start, env=env, text=True, capture_output=True, timeout=20)
            (root / 'initial.stdout.log').write_text(result.stdout)
            (root / 'initial.stderr.log').write_text(result.stderr)
            match = re.search(r'sub-dag=resume-child sub-run-id=(\S+)', result.stderr)
            if not match:
                raise RuntimeError('child run ID not found in Dagu trace')
            child_id = match.group(1)
            status_cmd = [args.dagu, 'status', '--run-id', 'resume-root', '--sub-run-id', child_id, '-f', 'json', 'poc-resume']
            before = json.loads(subprocess.run(status_cmd, env=env, capture_output=True, text=True, check=True).stdout)
            marker_absent_before = not marker.exists()
            endpoint = f'{base}/dag-runs/poc-resume/resume-root/sub-dag-runs/{child_id}/steps/review/approve'
            request = urllib.request.Request(endpoint, data=b'{}', headers={'Content-Type': 'application/json'}, method='POST')
            with urllib.request.urlopen(request, timeout=5) as response:
                decision = {'status': response.status, 'body': json.loads(response.read())}
            after = None
            deadline = time.monotonic() + 15
            while time.monotonic() < deadline:
                query = subprocess.run(status_cmd, env=env, capture_output=True, text=True)
                if query.returncode == 0:
                    after = json.loads(query.stdout)
                    if after['status'] == 'succeeded':
                        break
                time.sleep(.2)
            checks = {'child_waited': before['status'] == 'waiting' and marker_absent_before,
                      'approval_accepted': decision['status'] == 200,
                      'child_resumed': bool(after) and after['status'] == 'succeeded',
                      'parameter_persisted': marker.exists() and marker.read_text().strip() == 'scope-generation-7'}
            report = {'probe': 'nested-parameter-resume', 'dagu_version': version, 'commands': [scheduler, server, start, status_cmd],
                      'child_id': child_id, 'before': before, 'decision': decision, 'after': after, 'checks': checks,
                      'verdict': 'PASS' if all(checks.values()) else 'FAIL',
                      'scope': 'partial POC-02: synthetic approval and one child parameter; no human identity or complete nested resume coverage'}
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

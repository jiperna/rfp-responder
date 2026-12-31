#!/usr/bin/env python3
"""Probe a repeated Dagu child waiting after an earlier successful iteration."""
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
    root = (args.runs_dir / ('late-resume-' + uuid.uuid4().hex)).resolve()
    dags, state = root / 'home' / 'dags', root / 'state'
    dags.mkdir(parents=True)
    state.mkdir()
    shutil.copyfile(HERE / 'dags/poc-repeat-late-resume.yaml', dags / 'poc-repeat-late-resume.yaml')
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    env = dict(os.environ, DAGU_HOME=str(root / 'home'), DAGU_SCHEDULER_PORT='0', DAGU_SKIP_EXAMPLES='true', DAGU_AUTH_MODE='none')
    server = [args.dagu, 'server', '--host', '127.0.0.1', '--port', str(port), '--dags', str(dags)]
    scheduler = [args.dagu, 'scheduler', '--dags', str(dags)]
    start = [args.dagu, 'start', '--recursive-output', '--run-id', 'late-resume', str(dags / 'poc-repeat-late-resume.yaml'), '--', f'state_dir={state}', 'token=generation-7']
    procs = []
    base = f'http://127.0.0.1:{port}/api/v1'
    with (root / 'server.log').open('w') as serverlog, (root / 'scheduler.log').open('w') as schedlog:
        try:
            procs.append(subprocess.Popen(scheduler, env=env, stdout=schedlog, stderr=subprocess.STDOUT))
            procs.append(subprocess.Popen(server, env=env, stdout=serverlog, stderr=subprocess.STDOUT))
            for _ in range(50):
                try:
                    with urllib.request.urlopen(base + '/health', timeout=1):
                        break
                except urllib.error.HTTPError:
                    break
                except urllib.error.URLError:
                    time.sleep(.1)
            result = subprocess.run(start, env=env, text=True, capture_output=True, timeout=30)
            (root / 'initial.stdout.log').write_text(result.stdout)
            (root / 'initial.stderr.log').write_text(result.stderr)
            ids = list(dict.fromkeys(re.findall(r'sub-dag=late-review-child sub-run-id=(\S+)', result.stderr)))
            if len(ids) != 2:
                raise RuntimeError(f'expected two child runs, observed {len(ids)}')
            status_cmd = [args.dagu, 'status', '--run-id', 'late-resume', '-f', 'json', 'poc-repeat-late-resume']
            child_cmd = [args.dagu, 'status', '--run-id', 'late-resume', '--sub-run-id', ids[-1], '-f', 'json', 'poc-repeat-late-resume']
            def read(cmd):
                query = subprocess.run(cmd, env=env, text=True, capture_output=True)
                return json.loads(query.stdout) if query.returncode == 0 else None
            before, child_before = read(status_cmd), read(child_cmd)
            calls_before = (state / 'calls').read_text().splitlines() if (state / 'calls').exists() else []
            marker_before = (state / 'continued').exists()
            endpoint = f'{base}/dag-runs/poc-repeat-late-resume/late-resume/sub-dag-runs/{ids[-1]}/steps/review/approve'
            request = urllib.request.Request(endpoint, data=b'{}', headers={'Content-Type': 'application/json'}, method='POST')
            with urllib.request.urlopen(request, timeout=5) as response:
                decision = {'status': response.status, 'body': json.loads(response.read())}
            after = None
            deadline = time.monotonic() + 20
            while time.monotonic() < deadline:
                after = read(status_cmd)
                if after and after['status'] in {'succeeded', 'failed', 'aborted', 'rejected', 'partially_succeeded'}:
                    break
                time.sleep(.2)
            calls = (state / 'calls').read_text().splitlines() if (state / 'calls').exists() else []
            continued = (state / 'continued').read_text().splitlines() if (state / 'continued').exists() else []
            checks = {'first_iteration_completed_before_wait': calls_before == ['first:generation-7'] and not marker_before,
                      'second_child_waiting': before['status'] == 'waiting' and child_before['status'] == 'waiting',
                      'distinct_child_runs': len(ids) == 2 and ids[0] != ids[1],
                      'resume_uses_same_parameters_once': calls == ['first:generation-7', 'second:generation-7'] and continued == ['continued'],
                      'parent_succeeded': bool(after) and after['status'] == 'succeeded' and decision['status'] == 200}
            report = {'probe': 'repeat-late-resume', 'dagu_version': version, 'commands': [scheduler, server, start], 'child_ids': ids,
                      'before': before, 'child_before': child_before, 'decision': decision, 'after': after, 'calls': calls, 'checks': checks,
                      'verdict': 'PASS' if all(checks.values()) else 'FAIL',
                      'scope': 'synthetic local approval; no actual human identity, changed-base safety or distributed worker'}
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

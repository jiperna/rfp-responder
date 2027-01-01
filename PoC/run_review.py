#!/usr/bin/env python3
"""Exercise synthetic Dagu approval decisions via a loopback-only test server."""
import argparse
import json
import os
import shutil
import socket
import subprocess
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path
from review_store import Reviews

HERE = Path(__file__).resolve().parent


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--dagu', default='dagu')
    p.add_argument('--runs-dir', type=Path, default=HERE / '.runs')
    args = p.parse_args()
    version = subprocess.run([args.dagu, 'version'], check=True, capture_output=True, text=True).stdout.strip()
    if version != '2.32.1':
        p.error('requires Dagu 2.32.1')
    root = (args.runs_dir / ('review-' + uuid.uuid4().hex)).resolve()
    dags = root / 'home' / 'dags'
    dags.mkdir(parents=True)
    shutil.copyfile(HERE / 'dags/poc-review.yaml', dags / 'poc-review.yaml')
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    env = dict(os.environ, DAGU_HOME=str(root / 'home'), DAGU_SCHEDULER_PORT='0', DAGU_SKIP_EXAMPLES='true', DAGU_AUTH_MODE='none')
    scheduler_cmd = [args.dagu, 'scheduler', '--dags', str(dags)]
    server_cmd = [args.dagu, 'server', '--host', '127.0.0.1', '--port', str(port), '--dags', str(dags)]
    base = f'http://127.0.0.1:{port}/api/v1'
    review_store = Reviews(root / 'reviews.sqlite')
    evidence = {'dagu_version': version, 'server': server_cmd, 'scheduler': scheduler_cmd, 'runs': {}}

    def status(run):
        q = subprocess.run([args.dagu, 'status', '--run-id', run, '-f', 'json', 'poc-review'], env=env, text=True, capture_output=True)
        return json.loads(q.stdout) if q.returncode == 0 else None

    def wait_for(run, expected, timeout=20):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            value = status(run)
            if value and value['status'] in expected:
                return value
            time.sleep(.2)
        raise RuntimeError(f'{run} did not reach {expected}: {value}')

    def post(run, action, body):
        request = urllib.request.Request(f'{base}/dag-runs/poc-review/{run}/steps/review/{action}',
            data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'}, method='POST')
        with urllib.request.urlopen(request, timeout=5) as response:
            return {'status': response.status, 'body': json.loads(response.read())}

    processes = []
    with (root / 'scheduler.log').open('w') as schedlog, (root / 'server.log').open('w') as serverlog:
        try:
            processes.append(subprocess.Popen(scheduler_cmd, env=env, stdout=schedlog, stderr=subprocess.STDOUT))
            processes.append(subprocess.Popen(server_cmd, env=env, stdout=serverlog, stderr=subprocess.STDOUT))
            for i in range(50):
                try:
                    with urllib.request.urlopen(base + '/health', timeout=1):
                        break
                except urllib.error.HTTPError:
                    break  # HTTP response establishes that the local server is listening.
                except urllib.error.URLError:
                    time.sleep(.1)
            for run, action, body in [('approve-case', 'approve', {}), ('reject-case', 'reject', {'reason': 'synthetic rejection'}), ('changes-case', 'push-back', {'inputs': {'FEEDBACK': 'synthetic changes'}})]:
                started = subprocess.run([args.dagu, 'start', '--run-id', run, str(dags / 'poc-review.yaml'), '--', 'request_id=AP-1'], env=env, text=True, capture_output=True, timeout=20)
                (root / (run + '.stdout.log')).write_text(started.stdout)
                (root / (run + '.stderr.log')).write_text(started.stderr)
                digest = review_store.stage(run, 1, 'SNAP1', {'answer': 'synthetic', 'case': run})
                review_store.request('AP-' + run, run, 1, 'SNAP1', digest)
                review_store.bind_run('AP-' + run, run)
                before = wait_for(run, {'waiting'})
                response = post(run, action, body)
                if action == 'push-back':
                    deadline = time.monotonic() + 15
                    old_stdout = next(x['stdout'] for x in before['steps'] if x['name'] == 'review')
                    after = None
                    while time.monotonic() < deadline:
                        current = status(run)
                        if current and current['status'] == 'waiting' and next(x['stdout'] for x in current['steps'] if x['name'] == 'review') != old_stdout:
                            after = current
                            break
                        time.sleep(.2)
                    if after is None:
                        raise RuntimeError('push-back did not re-execute and wait')
                else:
                    after = wait_for(run, {'succeeded'} if action == 'approve' else {'rejected'})
                outcome = {'approve': 'approved', 'reject': 'rejected', 'push-back': 'changes_requested'}[action]
                review_store.reconcile('AP-' + run, actor='synthetic-reviewer', actor_kind='human', outcome=outcome, dagu_run=run, dagu_status=after['status'], current_base='SNAP1', review_iteration=response['body'].get('approvalIteration', 0))
                evidence['runs'][run] = {'candidate_digest': digest, 'start_exit': started.returncode, 'before': before, 'decision': response, 'after': after}
            checks = {
                'three_correlated_synthetic_decisions': review_store.db.execute('SELECT COUNT(*) FROM decision').fetchone()[0] == 3,
                'approve_resumes': evidence['runs']['approve-case']['after']['status'] == 'succeeded',
                'reject_stops_downstream': evidence['runs']['reject-case']['after']['status'] == 'rejected' and next(x['status'] for x in evidence['runs']['reject-case']['after']['steps'] if x['name'] == 'after_approval') != 'succeeded',
                'push_back_reexecutes': evidence['runs']['changes-case']['decision']['body'].get('approvalIteration') == 1 and evidence['runs']['changes-case']['after']['status'] == 'waiting',
            }
            evidence['requests'] = review_store.db.execute('SELECT id,candidate_id,revision,base,digest,dagu_run,state FROM request ORDER BY id').fetchall()
            evidence['decisions'] = review_store.db.execute('SELECT request_id,actor,outcome,dagu_status FROM decision ORDER BY request_id').fetchall()
            evidence['checks'] = checks
            evidence['verdict'] = 'PASS' if all(checks.values()) else 'FAIL'
            evidence['scope'] = 'partial POC-06: synthetic identity and candidate binding; no authenticated human attribution, protected store, or crash reconciliation'
            (root / 'report.json').write_text(json.dumps(evidence, indent=2) + '\n')
            print(json.dumps({'checks': checks, 'verdict': evidence['verdict'], 'scope': evidence['scope']}, indent=2))
            print('Evidence:', root)
            return 0 if all(checks.values()) else 1
        finally:
            review_store.close()
            for proc in reversed(processes):
                proc.terminate()
            for proc in reversed(processes):
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()


if __name__ == '__main__':
    raise SystemExit(main())

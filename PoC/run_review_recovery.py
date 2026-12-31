#!/usr/bin/env python3
"""Crash after saving a synthetic review request, then re-enter and enqueue it."""
import argparse
import json
import os
import shutil
import subprocess
import time
import uuid
from pathlib import Path
from review_store import Reviews

HERE = Path(__file__).resolve().parent


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dagu', default='dagu')
    p.add_argument('--runs-dir', type=Path, default=HERE / '.runs')
    args = p.parse_args()
    version = subprocess.run([args.dagu, 'version'], check=True, capture_output=True, text=True).stdout.strip()
    if version != '2.32.1':
        p.error('requires Dagu 2.32.1')
    root = (args.runs_dir / ('review-recovery-' + uuid.uuid4().hex)).resolve()
    state, dags = root / 'state', root / 'home' / 'dags'
    state.mkdir(parents=True)
    dags.mkdir(parents=True)
    for name in ('poc-review-recovery.yaml', 'poc-review.yaml'):
        shutil.copyfile(HERE / 'dags' / name, dags / name)
    env = dict(os.environ, DAGU_HOME=str(root / 'home'), DAGU_SCHEDULER_PORT='0', DAGU_SKIP_EXAMPLES='true')
    scheduler_cmd = [args.dagu, 'scheduler', '--dags', str(dags)]
    commands = []
    def run(run_id):
        cmd = [args.dagu, 'start', '--recursive-output', '--run-id', run_id, str(dags / 'poc-review-recovery.yaml'), '--', f'poc_dir={HERE}', f'state_dir={state}']
        commands.append(cmd)
        proc = subprocess.run(cmd, env=env, text=True, capture_output=True, timeout=30)
        (root / (run_id + '.stdout.log')).write_text(proc.stdout)
        (root / (run_id + '.stderr.log')).write_text(proc.stderr)
        return proc
    with (root / 'scheduler.log').open('w') as log:
        scheduler = subprocess.Popen(scheduler_cmd, env=env, stdout=log, stderr=subprocess.STDOUT)
        try:
            first = run('crashed')
            store = Reviews(state / 'reviews.sqlite')
            after_crash = store.db.execute('SELECT id,dagu_run,state FROM request').fetchall()
            store.close()
            second = run('reentered')
            store = Reviews(state / 'reviews.sqlite')
            rows = store.db.execute('SELECT id,dagu_run,state FROM request').fetchall()
            store.close()
            child_status = None
            if len(rows) == 1 and rows[0][1]:
                deadline = time.monotonic() + 15
                while time.monotonic() < deadline:
                    q = subprocess.run([args.dagu, 'status', '--run-id', rows[0][1], '-f', 'json', 'poc-review'], env=env, text=True, capture_output=True)
                    if q.returncode == 0:
                        child_status = json.loads(q.stdout)
                        if child_status['status'] == 'waiting':
                            break
                    time.sleep(.2)
            checks = {'first_failed_after_save': first.returncode != 0 and (state / 'crash-before-enqueue').exists() and after_crash == [('AP1', None, 'pending')],
                      'reentry_succeeded': second.returncode == 0,
                      'one_request_bound': len(rows) == 1 and rows[0][0] == 'AP1' and bool(rows[0][1]) and rows[0][2] == 'pending',
                      'bound_review_waiting': bool(child_status) and child_status['status'] == 'waiting'}
            report = {'probe': 'review-request-recovery', 'dagu_version': version, 'commands': [scheduler_cmd] + commands,
                      'after_crash': after_crash, 'after_reentry': rows, 'child_status': child_status, 'checks': checks,
                      'verdict': 'PASS' if all(checks.values()) else 'FAIL',
                      'scope': 'partial POC-06: crash before enqueue only; duplicate launch after enqueue and real human decision not tested'}
            (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
            print(json.dumps(report, indent=2))
            print('Evidence:', root)
            return 0 if all(checks.values()) else 1
        finally:
            scheduler.terminate()
            scheduler.wait(timeout=10)


if __name__ == '__main__':
    raise SystemExit(main())

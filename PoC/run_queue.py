#!/usr/bin/env python3
"""Probe a real detached Dagu approval using an isolated local scheduler."""
import argparse
import json
import os
import shutil
import subprocess
import time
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
    root = (args.runs_dir / ('queue-' + uuid.uuid4().hex)).resolve()
    dags = root / 'home' / 'dags'
    dags.mkdir(parents=True)
    for name in ('poc-review.yaml', 'poc-enqueue.yaml'):
        shutil.copyfile(HERE / 'dags' / name, dags / name)
    env = dict(os.environ, DAGU_HOME=str(root / 'home'), DAGU_SCHEDULER_PORT='0', DAGU_SKIP_EXAMPLES='true')
    meta, marker = root / 'enqueue.json', root / 'independent.txt'
    sched_cmd = [args.dagu, 'scheduler', '--dags', str(dags)]
    parent_cmd = [args.dagu, 'start', '--run-id', 'parent', str(dags / 'poc-enqueue.yaml'), '--', f'metadata={meta}', f'marker={marker}']
    status = None
    waited_before_independent = False
    parent = None
    with (root / 'scheduler.log').open('w') as log:
        scheduler = subprocess.Popen(sched_cmd, env=env, stdout=log, stderr=subprocess.STDOUT)
        try:
            parent = subprocess.Popen(parent_cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            deadline = time.monotonic() + 25
            while time.monotonic() < deadline:
                if meta.exists():
                    run_id = json.loads(meta.read_text())['dagRunId']
                    query = subprocess.run([args.dagu, 'status', '--run-id', run_id, '-f', 'json', 'poc-review'], env=env, capture_output=True, text=True)
                    if query.returncode == 0:
                        status = json.loads(query.stdout)
                        if status.get('status') == 'waiting' and not marker.exists() and parent.poll() is None:
                            waited_before_independent = True
                            break
                if parent.poll() is not None:
                    break
                time.sleep(.2)
            stdout, stderr = parent.communicate(timeout=20)
            (root / 'parent.stdout.log').write_text(stdout)
            (root / 'parent.stderr.log').write_text(stderr)
            if status:
                (root / 'review-status.json').write_text(json.dumps(status, indent=2) + '\n')
            checks = {'review_waited_while_parent_running': waited_before_independent,
                      'parent_succeeded': parent.returncode == 0,
                      'independent_completed': marker.exists(),
                      'review_downstream_not_started': bool(status) and any(x['name'] == 'after_approval' and x['status'] == 'not_started' for x in status['steps'])}
            report = {'probe': 'detached-native-review', 'dagu_version': version, 'commands': [sched_cmd, parent_cmd],
                      'checks': checks, 'verdict': 'PASS' if all(checks.values()) else 'FAIL',
                      'scope': 'partial POC-05; no candidate binding, decisions, identity, reconciliation or persistence checks'}
            (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
            print(json.dumps(report, indent=2))
            print('Evidence:', root)
            return 0 if all(checks.values()) else 1
        finally:
            if parent and parent.poll() is None:
                parent.terminate()
                parent.wait(timeout=10)
            scheduler.terminate()
            scheduler.wait(timeout=10)


if __name__ == '__main__':
    raise SystemExit(main())

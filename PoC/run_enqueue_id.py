#!/usr/bin/env python3
"""Probe duplicate enqueues with a caller-supplied Dagu run ID."""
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
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dagu', default='dagu')
    p.add_argument('--runs-dir', type=Path, default=HERE / '.runs')
    args = p.parse_args()
    version = subprocess.run([args.dagu, 'version'], check=True, capture_output=True, text=True).stdout.strip()
    if version != '2.32.1':
        p.error('requires Dagu 2.32.1')
    root = (args.runs_dir / ('enqueue-id-' + uuid.uuid4().hex)).resolve()
    dags = root / 'home' / 'dags'
    dags.mkdir(parents=True)
    shutil.copyfile(HERE / 'dags/poc-review.yaml', dags / 'poc-review.yaml')
    env = dict(os.environ, DAGU_HOME=str(root / 'home'), DAGU_SCHEDULER_PORT='0', DAGU_SKIP_EXAMPLES='true')
    scheduler_cmd = [args.dagu, 'scheduler', '--dags', str(dags)]
    results = []
    with (root / 'scheduler.log').open('w') as log:
        scheduler = subprocess.Popen(scheduler_cmd, env=env, stdout=log, stderr=subprocess.STDOUT)
        try:
            for name, request_id in [('first', 'AP-1'), ('same', 'AP-1'), ('conflict', 'AP-OTHER')]:
                cmd = [args.dagu, 'enqueue', '--run-id', 'AP-1', str(dags / 'poc-review.yaml'), '--', f'request_id={request_id}']
                proc = subprocess.run(cmd, env=env, text=True, capture_output=True, timeout=30)
                (root / (name + '.stdout.log')).write_text(proc.stdout)
                (root / (name + '.stderr.log')).write_text(proc.stderr)
                results.append({'case': name, 'command': cmd, 'exit': proc.returncode,
                                'already_exists': 'already exists' in proc.stderr})
                if name == 'first':
                    deadline = time.monotonic() + 15
                    while time.monotonic() < deadline:
                        status = subprocess.run([args.dagu, 'status', '--run-id', 'AP-1', '-f', 'json', 'poc-review'], env=env, text=True, capture_output=True)
                        if status.returncode == 0 and json.loads(status.stdout)['status'] == 'waiting':
                            break
                        time.sleep(.2)
            history_query = subprocess.run([args.dagu, 'history', '-f', 'json', 'poc-review'], env=env, text=True, capture_output=True, check=True)
            history = json.loads(history_query.stdout)
            checks = {'first_enqueued': results[0]['exit'] == 0,
                      'same_id_refused': results[1]['exit'] != 0 and results[1]['already_exists'],
                      'conflicting_params_refused': results[2]['exit'] != 0 and results[2]['already_exists'],
                      'one_original_waiting_run': len(history) == 1 and history[0]['dagRunId'] == 'AP-1' and history[0]['status'] == 'waiting' and history[0]['params'] == 'request_id=AP-1'}
            report = {'probe': 'caller-supplied-enqueue-id', 'dagu_version': version, 'results': results, 'history': history,
                      'checks': checks, 'verdict': 'PASS' if all(checks.values()) else 'FAIL',
                      'finding': 'The Dagu CLI rejected duplicate explicit run IDs, including a conflicting request, without overwriting the waiting run.',
                      'scope': 'CLI primitive only; not native dag.enqueue, crash-atomicity or an approved integration design'}
            (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
            print(json.dumps(report, indent=2))
            print('Evidence:', root)
            return 0 if all(checks.values()) else 1
        finally:
            scheduler.terminate()
            scheduler.wait(timeout=10)


if __name__ == '__main__':
    raise SystemExit(main())

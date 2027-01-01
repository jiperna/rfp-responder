#!/usr/bin/env python3
"""Probe a real Dagu cancellation and a separate single-writer epoch fence."""
import argparse
import json
import os
import subprocess
import time
import uuid
from pathlib import Path
from ledger import Ledger, ProtocolError

HERE = Path(__file__).resolve().parent


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--dagu', default='dagu')
    p.add_argument('--runs-dir', type=Path, default=HERE / '.runs')
    args = p.parse_args()
    version = subprocess.run([args.dagu, 'version'], check=True, capture_output=True, text=True).stdout.strip()
    if version != '2.32.1':
        p.error('requires Dagu 2.32.1')
    root = (args.runs_dir / ('fence-' + uuid.uuid4().hex)).resolve()
    root.mkdir(parents=True)
    env = dict(os.environ, DAGU_HOME=str(root / 'home'), DAGU_SKIP_EXAMPLES='true')
    store = Ledger(root / 'ledger')
    old_epoch = store.admit('old-controller')
    dag = str(HERE / 'dags/poc-cancel.yaml')
    start_cmd = [args.dagu, 'start', '--run-id', 'old-run', dag, '--', 'delay=30']
    proc = subprocess.Popen(start_cmd, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    cancelled = False
    try:
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            status = subprocess.run([args.dagu, 'status', '--run-id', 'old-run', '-f', 'json', 'poc-cancel'], env=env, text=True, capture_output=True)
            if status.returncode == 0 and json.loads(status.stdout)['status'] == 'running':
                break
            if proc.poll() is not None:
                raise RuntimeError('run ended before cancellation')
            time.sleep(.2)
        else:
            raise RuntimeError('run did not start')
        stop_cmd = [args.dagu, 'stop', '--run-id', 'old-run', 'poc-cancel']
        stopped = subprocess.run(stop_cmd, env=env, capture_output=True, text=True, timeout=20)
        stdout, stderr = proc.communicate(timeout=20)
        (root / 'old.stdout.log').write_text(stdout)
        (root / 'old.stderr.log').write_text(stderr)
        (root / 'stop.stdout.log').write_text(stopped.stdout)
        (root / 'stop.stderr.log').write_text(stopped.stderr)
        final_status = subprocess.run([args.dagu, 'status', '--run-id', 'old-run', '-f', 'json', 'poc-cancel'], env=env, capture_output=True, text=True, check=True)
        observed = json.loads(final_status.stdout)
        cancelled = stopped.returncode == 0 and observed['status'] == 'aborted'
        new_epoch = store.admit('new-controller', replace=True)
        old_fenced = False
        try:
            store.publish('old-controller', old_epoch, 'late', 'GENESIS', {'answer': 'obsolete'})
        except ProtocolError:
            old_fenced = True
        new_snapshot = store.publish('new-controller', new_epoch, 'current', 'GENESIS', {'answer': 'current'})
        reentry_cmd = [args.dagu, 'start', '--run-id', 'new-run', dag, '--', 'delay=0']
        reentry = subprocess.run(reentry_cmd, env=env, text=True, capture_output=True, timeout=20)
        (root / 'new.stdout.log').write_text(reentry.stdout)
        (root / 'new.stderr.log').write_text(reentry.stderr)
        checks = {'dagu_cancelled_old_run': cancelled, 'new_run_succeeded': reentry.returncode == 0,
                  'obsolete_epoch_refused': old_fenced, 'new_epoch_published': store.read_current(new_snapshot) == {'answer': 'current'}}
        report = {'probe': 'cancel-and-fence', 'dagu_version': version, 'commands': [start_cmd, stop_cmd, reentry_cmd],
                  'cancel_status': observed, 'old_epoch': old_epoch, 'new_epoch': new_epoch, 'checks': checks,
                  'verdict': 'PASS' if all(checks.values()) else 'FAIL',
                  'scope': 'partial POC-08: Dagu cancellation and separate synthetic single-writer fence; no integrated admission or OS access enforcement'}
        (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
        print(json.dumps(report, indent=2))
        print('Evidence:', root)
        return 0 if all(checks.values()) else 1
    finally:
        if proc.poll() is None:
            proc.terminate()
            proc.communicate(timeout=10)
        store.close()


if __name__ == '__main__':
    raise SystemExit(main())

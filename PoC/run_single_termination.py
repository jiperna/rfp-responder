#!/usr/bin/env python3
"""Observe stopped and timed-out Dagu work and later starts for the same item."""
import argparse
import json
import os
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
    root = (args.runs_dir / ('single-termination-' + uuid.uuid4().hex)).resolve()
    dags = root / 'home' / 'dags'
    dags.mkdir(parents=True)
    original = (HERE / 'dags/poc-single-instance.yaml').read_text()
    normal = dags / 'poc-single-instance.yaml'
    normal.write_text(original)
    timed = dags / 'poc-single-timeout.yaml'
    timed.write_text('timeout_sec: 1\n' + original)
    events = root / 'events.jsonl'
    env = dict(os.environ, DAGU_HOME=str(root / 'home'), DAGU_SKIP_EXAMPLES='true')
    calls = []

    def command(dag, label):
        return [args.dagu, 'start', '--run-id', label, str(dag), '--', 'item_id=Q1',
                'label=' + label, 'events=' + str(events),
                'helper=' + str(HERE / 'instance_probe_step.py'), 'outcome=ok']

    def record(label, result):
        calls.append({'label': label, 'exit': result.returncode, 'stderr': result.stderr})

    def read_events():
        return [json.loads(x) for x in events.read_text().splitlines()] if events.exists() else []

    proc = subprocess.Popen(command(normal, 'cancelled'), env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            if any(r['label'] == 'cancelled' and r['event'] == 'start' for r in read_events()):
                break
            if proc.poll() is not None:
                raise RuntimeError('work exited before cancellation')
            time.sleep(.05)
        else:
            raise RuntimeError('work did not start')
        stop = subprocess.run([args.dagu, 'stop', '--run-id', 'cancelled', 'poc-single-instance'],
                              env=env, text=True, capture_output=True, timeout=20)
        record('stop', stop)
        _, stderr = proc.communicate(timeout=20)
        calls.append({'label': 'cancelled', 'exit': proc.returncode, 'stderr': stderr})
    finally:
        if proc.poll() is None:
            proc.terminate()
            proc.communicate(timeout=10)
    cancel_status = subprocess.run([args.dagu, 'status', '--run-id', 'cancelled', '-f', 'json', 'poc-single-instance'],
                                   env=env, text=True, capture_output=True, check=True)
    record('after-cancel', subprocess.run(command(normal, 'after-cancel'), env=env, text=True, capture_output=True, timeout=20))
    record('timeout', subprocess.run(command(timed, 'timeout'), env=env, text=True, capture_output=True, timeout=20))
    timeout_status = subprocess.run([args.dagu, 'status', '--run-id', 'timeout', '-f', 'json', 'poc-single-timeout'],
                                    env=env, text=True, capture_output=True, check=True)
    record('after-timeout', subprocess.run(command(normal, 'after-timeout'), env=env, text=True, capture_output=True, timeout=20))
    records = read_events()
    statuses = {'cancelled': json.loads(cancel_status.stdout)['status'],
                'timeout': json.loads(timeout_status.stdout)['status']}
    exits = {call['label']: call['exit'] for call in calls}
    seen = {(r['label'], r['event']) for r in records}
    checks = {'stop_completed_and_aborted': exits['stop'] == 0 and statuses['cancelled'] == 'aborted',
              'stopped_work_did_not_finish': ('cancelled', 'start') in seen and ('cancelled', 'end') not in seen,
              'run_after_cancellation_succeeded': exits['after-cancel'] == 0,
              'timeout_was_nonzero_and_work_incomplete': exits['timeout'] != 0 and ('timeout', 'start') in seen and ('timeout', 'end') not in seen,
              'run_after_timeout_succeeded': exits['after-timeout'] == 0}
    report = {'probe': 'direct-start-termination', 'dagu_version': version,
              'scope': 'Local synthetic process only; no application admission, detached subprocesses, in-flight external operations, crash or distributed fencing.',
              'statuses': statuses, 'checks': checks, 'calls': calls, 'events': records}
    (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print('Evidence:', root)
    print(json.dumps({'statuses': statuses, 'checks': checks}, indent=2))
    return 0 if all(checks.values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())

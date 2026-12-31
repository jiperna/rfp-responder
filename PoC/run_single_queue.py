#!/usr/bin/env python3
"""Observe a global one-slot Dagu queue and a direct-start bypass."""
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
    root = (args.runs_dir / ('single-queue-' + uuid.uuid4().hex)).resolve()
    home = root / 'home'
    dags = home / 'dags'
    dags.mkdir(parents=True)
    (home / 'config.yaml').write_text('queues:\n  enabled: true\n  config:\n    - name: shared\n      max_active_runs: 1\n')
    dag = dags / 'poc-single-instance.yaml'
    dag.write_text('queue: shared\n' + (HERE / 'dags/poc-single-instance.yaml').read_text())
    events = root / 'events.jsonl'
    env = dict(os.environ, DAGU_HOME=str(home), DAGU_SCHEDULER_PORT='0', DAGU_SKIP_EXAMPLES='true')
    subprocess.run([args.dagu, 'validate', str(dag)], env=env, check=True, capture_output=True)
    calls = []

    def command(action, label):
        return [args.dagu, action, '--run-id', label, str(dag), '--', 'item_id=Q1',
                'label=' + label, 'events=' + str(events),
                'helper=' + str(HERE / 'instance_probe_step.py'), 'outcome=ok']

    for label in ('queued-A', 'queued-B'):
        run = subprocess.run(command('enqueue', label), env=env, text=True, capture_output=True, timeout=30)
        calls.append({'label': label, 'exit': run.returncode, 'stderr': run.stderr})
    with (root / 'scheduler.log').open('w') as log:
        scheduler = subprocess.Popen([args.dagu, 'scheduler', '--dags', str(dags)], env=env, stdout=log, stderr=subprocess.STDOUT)
        try:
            deadline = time.monotonic() + 30
            while time.monotonic() < deadline:
                records = [json.loads(x) for x in events.read_text().splitlines()] if events.exists() else []
                if any(r['label'] == 'queued-A' and r['event'] == 'start' for r in records):
                    break
                time.sleep(.05)
            direct = subprocess.run(command('start', 'direct'), env=env, text=True, capture_output=True, timeout=30)
            calls.append({'label': 'direct', 'exit': direct.returncode, 'stderr': direct.stderr})
            while time.monotonic() < deadline:
                records = [json.loads(x) for x in events.read_text().splitlines()] if events.exists() else []
                if all(any(r['label'] == label and r['event'] == 'end' for r in records) for label in ('queued-A', 'queued-B')):
                    break
                time.sleep(.1)
        finally:
            scheduler.terminate()
            scheduler.wait(timeout=10)
    ts = {(r['label'], r['event']): r['time_ns'] for r in records}

    def overlap(a, b):
        if not all((label, event) in ts for label in (a, b) for event in ('start', 'end')):
            return None
        return max(ts[a, 'start'], ts[b, 'start']) < min(ts[a, 'end'], ts[b, 'end'])

    checks = {'both_queue_submissions_succeeded': all(c['exit'] == 0 for c in calls[:2]),
              'queued_runs_did_not_overlap': overlap('queued-A', 'queued-B') is False,
              'direct_start_overlapped_queue': overlap('queued-A', 'direct') is True}
    report = {'probe': 'one-slot-global-queue', 'dagu_version': version,
              'scope': 'One global queue, one local scheduler, direct CLI bypass; same synthetic business ID. No application admission or review enforcement.',
              'checks': checks, 'calls': calls, 'events': records}
    (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print('Evidence:', root)
    print(json.dumps(checks, indent=2))
    return 0 if all(checks.values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())

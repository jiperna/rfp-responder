#!/usr/bin/env python3
"""Observe Dagu direct starts for synthetic item IDs and distinct run IDs."""
import argparse
import json
import os
import shutil
import subprocess
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dagu', default='dagu')
    parser.add_argument('--runs-dir', type=Path, default=HERE / '.runs')
    args = parser.parse_args()
    version = subprocess.run([args.dagu, 'version'], check=True, capture_output=True, text=True).stdout.strip()
    if version != '2.32.1':
        parser.error('requires Dagu 2.32.1')
    root = (args.runs_dir / ('single-instance-' + uuid.uuid4().hex)).resolve()
    dags = root / 'home' / 'dags'
    dags.mkdir(parents=True)
    dag = dags / 'poc-single-instance.yaml'
    shutil.copyfile(HERE / 'dags/poc-single-instance.yaml', dag)
    events = root / 'events.jsonl'
    env = dict(os.environ, DAGU_HOME=str(root / 'home'), DAGU_SKIP_EXAMPLES='true')
    subprocess.run([args.dagu, 'validate', str(dag)], env=env, check=True, capture_output=True)
    results = []

    def start(label, item='Q1', outcome='ok'):
        cmd = [args.dagu, 'start', '--run-id', label, str(dag), '--',
               'item_id=' + item, 'label=' + label, 'events=' + str(events),
               'helper=' + str(HERE / 'instance_probe_step.py'), 'outcome=' + outcome]
        return subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    def finish(label, proc):
        stdout, stderr = proc.communicate(timeout=30)
        results.append({'label': label, 'exit': proc.returncode, 'stdout': stdout, 'stderr': stderr})

    # Distinct Dagu run IDs, same business ID. Intervals reveal overlap even if
    # command return codes or Dagu histories appear superficially successful.
    a = start('same-A')
    b = start('same-B')
    finish('same-A', a)
    finish('same-B', b)
    failed = start('failure', outcome='fail')
    finish('failure', failed)
    after = start('after-failure')
    finish('after-failure', after)
    # A human-review marker is outside Dagu, as in the agreed architecture.
    # The direct start deliberately does not consult the marker.
    (root / 'pending-human-review.json').write_text(json.dumps({'item': 'Q1', 'state': 'waiting'}) + '\n')
    waiting = start('during-review')
    finish('during-review', waiting)
    records = [json.loads(line) for line in events.read_text().splitlines()] if events.exists() else []
    times = {(r['label'], r['event']): r['time_ns'] for r in records}
    overlap = (all((name, event) in times for name in ('same-A', 'same-B') for event in ('start', 'end'))
               and max(times['same-A', 'start'], times['same-B', 'start'])
               < min(times['same-A', 'end'], times['same-B', 'end']))
    exits = {r['label']: r['exit'] for r in results}
    checks = {'same_item_overlapped': overlap and exits['same-A'] == exits['same-B'] == 0,
              'failure_was_nonzero': exits['failure'] != 0 and ('failure', 'end') in times,
              'fresh_run_after_failure_succeeded': exits['after-failure'] == 0,
              'direct_start_during_app_review_succeeded': exits['during-review'] == 0
                  and ('during-review', 'start') in times}
    report = {'probe': 'direct-start-same-item', 'dagu_version': version,
              'scope': 'Direct CLI starts, one host and one synthetic DAG; review marker is external application state, no admission layer, queues or distributed workers.',
              'configured_max_active_runs': 1, 'checks': checks, 'results': results, 'events': records}
    (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print('Evidence:', root)
    print(json.dumps(checks, indent=2))
    return 0 if all(checks.values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())

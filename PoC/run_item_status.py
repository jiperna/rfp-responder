#!/usr/bin/env python3
"""Probe Dagu status/history lookup by synthetic item label and run ID."""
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
    root = (args.runs_dir / ('item-status-' + uuid.uuid4().hex)).resolve()
    dags = root / 'home' / 'dags'
    dags.mkdir(parents=True)
    content = (HERE / 'dags/poc-single-instance.yaml').read_text()
    normal = dags / 'poc-single-instance.yaml'
    normal.write_text(content)
    timeout_dag = dags / 'poc-single-timeout.yaml'
    timeout_dag.write_text('timeout_sec: 1\n' + content)
    events = root / 'events.jsonl'
    env = dict(os.environ, DAGU_HOME=str(root / 'home'), DAGU_SKIP_EXAMPLES='true')
    observations = []

    def call(label, cmd):
        result = subprocess.run(cmd, env=env, text=True, capture_output=True, timeout=30)
        try:
            data = json.loads(result.stdout)
        except json.JSONDecodeError:
            data = None
        observations.append({'query': label, 'command': cmd, 'exit': result.returncode,
                             'data': data, 'stderr': result.stderr})
        return result, data

    def start(dag, run_id, item, outcome='ok'):
        cmd = [args.dagu, 'start', '--labels', 'item=' + item, '--run-id', run_id, str(dag), '--',
               'item_id=' + item, 'label=' + run_id, 'events=' + str(events),
               'helper=' + str(HERE / 'instance_probe_step.py'), 'outcome=' + outcome]
        return subprocess.Popen(cmd, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    def status(dag_name, run_id, label):
        return call(label, [args.dagu, 'status', '--run-id', run_id, '-f', 'json', dag_name])

    def history(item, label, statuses='running'):
        return call(label, [args.dagu, 'history', '--labels', 'item=' + item,
                            '--status', statuses, '-f', 'json'])

    def wait_running(dag_name, run_id):
        until = time.monotonic() + 10
        while time.monotonic() < until:
            r = subprocess.run([args.dagu, 'status', '--run-id', run_id, '-f', 'json', dag_name],
                               env=env, text=True, capture_output=True)
            if r.returncode == 0 and json.loads(r.stdout)['status'] == 'running':
                return
            time.sleep(.05)
        raise RuntimeError(run_id + ' did not become running')

    runs = [start(normal, 'run-one', 'Q1'), start(normal, 'run-case', 'q1'), start(normal, 'run-other', 'Q10')]
    try:
        for run_id in ('run-one', 'run-case', 'run-other'):
            wait_running('poc-single-instance', run_id)
        _, running = status('poc-single-instance', 'run-one', 'known-run-running')
        wrong_result, wrong_id = status('poc-single-instance', 'Q1', 'item-id-as-run-id')
        _, q1 = history('Q1', 'running-item-Q1')
        _, q10 = history('Q10', 'running-item-Q10')
        _, absent = history('Q2', 'running-item-Q2')
        queued_cmd = [args.dagu, 'enqueue', '--labels', 'item=Q1', '--run-id', 'run-queued', str(normal), '--',
                      'item_id=Q1', 'label=run-queued', 'events=' + str(events),
                      'helper=' + str(HERE / 'instance_probe_step.py'), 'outcome=ok']
        queued_result, _ = call('enqueue', queued_cmd)
        _, active = history('Q1', 'active-item-Q1', 'running,queued')
        for run in runs:
            run.communicate(timeout=20)
        _, completed = status('poc-single-instance', 'run-one', 'known-run-completed')
        _, after_done = history('Q1', 'running-item-Q1-after-completion')
        failed = start(normal, 'run-failed', 'Q1', 'fail')
        failed.communicate(timeout=20)
        _, failure = status('poc-single-instance', 'run-failed', 'known-run-failed')
        cancelled = start(normal, 'run-cancel', 'Q1')
        wait_running('poc-single-instance', 'run-cancel')
        call('stop', [args.dagu, 'stop', '--run-id', 'run-cancel', 'poc-single-instance'])
        cancelled.communicate(timeout=20)
        _, cancelled_status = status('poc-single-instance', 'run-cancel', 'known-run-cancelled')
        timed = start(timeout_dag, 'run-timeout', 'Q1')
        timed.communicate(timeout=20)
        _, timeout_status = status('poc-single-timeout', 'run-timeout', 'known-run-timeout')
    finally:
        for run in runs:
            if run.poll() is None:
                run.terminate()
                run.communicate(timeout=10)
    def ids(data):
        return {r['dagRunId'] for r in data} if isinstance(data, list) else set()
    checks = {'known_run_reports_running': isinstance(running, dict) and running.get('status') == 'running',
              'item_id_is_not_run_id': wrong_result.returncode != 0 and wrong_id is None,
              'label_finds_matching_running_runs': ids(q1) == {'run-one', 'run-case'},
              'labels_case_fold_distinct_item_ids': ids(q1) == {'run-one', 'run-case'},
              'label_does_not_match_Q10_as_Q1': ids(q10) == {'run-other'},
              'missing_label_finds_no_running_runs': isinstance(absent, list) and not absent,
              'active_filter_includes_queued': queued_result.returncode == 0 and 'run-queued' in ids(active),
              'completed_run_not_running': isinstance(completed, dict) and completed.get('status') == 'succeeded' and isinstance(after_done, list) and not after_done,
              'failure_reported': isinstance(failure, dict) and failure.get('status') == 'failed',
              'cancellation_reported': isinstance(cancelled_status, dict) and cancelled_status.get('status') == 'aborted',
              'timeout_reported': isinstance(timeout_status, dict) and timeout_status.get('status') == 'failed'}
    report = {'probe': 'item-status-lookup', 'dagu_version': version,
              'scope': 'Local direct root runs with explicit labels; no guarantee labels are universal, no pagination/race/crash/distributed/review-state validation.',
              'checks': checks, 'observations': observations}
    (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print('Evidence:', root)
    print(json.dumps(checks, indent=2))
    return 0 if all(checks.values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())

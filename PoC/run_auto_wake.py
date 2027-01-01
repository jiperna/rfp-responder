#!/usr/bin/env python3
"""Probe webhook wake-up of a Dagu-controlled synthetic ready pool."""
import argparse
import json
import os
import secrets
import socket
import sqlite3
import subprocess
import time
import urllib.error
import urllib.request
import uuid
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dagu', default='dagu')
    p.add_argument('--runs-dir', type=Path, default=HERE / '.runs')
    args = p.parse_args()
    version = subprocess.run([args.dagu, 'version'], check=True, text=True, capture_output=True).stdout.strip()
    if version != '2.32.1':
        p.error('requires Dagu 2.32.1')
    root = (args.runs_dir / ('auto-wake-' + uuid.uuid4().hex)).resolve()
    home, dags = root / 'home', root / 'home' / 'dags'
    dags.mkdir(parents=True)
    (home / 'config.yaml').write_text('queues:\n  enabled: true\n  config:\n    - name: shared\n      max_active_runs: 1\n')
    dag = dags / 'poc-auto-wake.yaml'
    text = (HERE / 'dags/poc-auto-wake.yaml').read_text()
    text = text.replace('  - name: fixture\n    required: true',
                        '  - name: fixture\n    default: ' + json.dumps(str(root)), 1)
    text = text.replace('  - name: helper\n    required: true',
                        '  - name: helper\n    default: ' + json.dumps(str(HERE / 'wake_fixture.py')), 1)
    dag.write_text(text)
    db = sqlite3.connect(root / 'fixture.sqlite', timeout=20, isolation_level=None)
    db.execute('CREATE TABLE controller(state TEXT NOT NULL)')
    db.execute("INSERT INTO controller VALUES ('asleep')")
    db.execute('CREATE TABLE work(seq INTEGER PRIMARY KEY AUTOINCREMENT, id TEXT UNIQUE, state TEXT NOT NULL)')
    db.execute('CREATE TABLE event(seq INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT, run_id TEXT, item TEXT, time_ns INTEGER)')
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    base = f'http://127.0.0.1:{port}/api/v1'
    password = secrets.token_urlsafe(24)
    env = dict(os.environ, DAGU_HOME=str(home), DAGU_SKIP_EXAMPLES='true', DAGU_SCHEDULER_PORT='0',
               DAGU_AUTH_MODE='builtin', DAGU_AUTH_BUILTIN_INITIAL_ADMIN_USERNAME='poc-admin',
               DAGU_AUTH_BUILTIN_INITIAL_ADMIN_PASSWORD=password)
    subprocess.run([args.dagu, 'validate', str(dag)], env=env, check=True, capture_output=True)
    observations = []
    logs = [(root / name).open('w') for name in ('server.log', 'scheduler.log')]
    server = subprocess.Popen([args.dagu, 'server', '--host', '127.0.0.1', '--port', str(port), '--dags', str(dags)],
                              env=env, stdout=logs[0], stderr=subprocess.STDOUT)
    scheduler = None

    def request(method, path, body=None, token=None, target_base=None):
        headers = {'Content-Type': 'application/json'}
        if token:
            headers['Authorization'] = 'Bearer ' + token
        data = json.dumps(body).encode() if body is not None else (b'' if method == 'POST' else None)
        req = urllib.request.Request((target_base or base) + path, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=5) as response:
                raw, code = response.read(), response.status
        except urllib.error.HTTPError as error:
            raw, code = error.read(), error.code
        try:
            result = json.loads(raw) if raw else {}
        except json.JSONDecodeError:
            result = {}
        return code, result

    def wait(label, predicate, timeout=30):
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            if predicate():
                return
            time.sleep(.05)
        raise RuntimeError('timed out waiting for ' + label)

    def has_event(kind, item=None):
        return db.execute('SELECT 1 FROM event WHERE kind=? AND (item=? OR ? IS NULL) LIMIT 1',
                          (kind, item, item)).fetchone() is not None

    def item_state(item):
        row = db.execute('SELECT state FROM work WHERE id=?', (item,)).fetchone()
        return row[0] if row else None

    def add_and_wake(item, run_id, hook_token, target_base=None):
        # Add ready work before checking the controller; the check itself is
        # serialized with the controller's query/sleep transition.
        db.execute('BEGIN IMMEDIATE')
        db.execute("INSERT INTO work(id, state) VALUES (?, 'ready')", (item,))
        db.commit()
        db.execute('BEGIN IMMEDIATE')
        state = db.execute('SELECT state FROM controller').fetchone()[0]
        needs_signal = state in ('asleep', 'stopping')
        if needs_signal:
            db.execute("UPDATE controller SET state='starting'")
        db.execute('INSERT INTO event(kind, run_id, item, time_ns) VALUES (?, ?, ?, ?)',
                   ('wake-check-' + state, run_id, item, time.time_ns()))
        db.commit()
        code = None
        response_id = None
        network_failure = False
        if needs_signal:
            try:
                code, result = request('POST', '/webhooks/poc-auto-wake', {'dagRunId': run_id}, hook_token, target_base)
                response_id = result.get('dagRunId')
            except urllib.error.URLError:
                network_failure = True
                db.execute('BEGIN IMMEDIATE')
                db.execute("UPDATE controller SET state='unknown'")
                db.commit()
        observations.append({'item': item, 'state_at_wake_check': state, 'signal_sent': needs_signal,
                             'webhook_http': code, 'returned_run_id': response_id, 'network_failure': network_failure})
        return state, code

    try:
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            try:
                code, login = request('POST', '/auth/login', {'username': 'poc-admin', 'password': password})
                if code == 200 and login.get('token'):
                    break
            except urllib.error.URLError:
                time.sleep(.1)
        else:
            raise RuntimeError('test server did not start')
        admin = login['token']
        code, hook = request('POST', '/dags/poc-auto-wake/webhook', token=admin)
        if code != 201 or not hook.get('token'):
            raise RuntimeError('test webhook creation failed: HTTP ' + str(code))
        token = hook['token']
        (root / 'pause-on-empty').touch()
        first_state, first_code = add_and_wake('Q1', 'wake-1', token)
        # Queue another item before the scheduler starts, making STARTING
        # deterministic rather than relying on process timing.
        starting_state, starting_code = add_and_wake('Q0', 'unused-while-starting', token)
        scheduler = subprocess.Popen([args.dagu, 'scheduler', '--dags', str(dags)], env=env,
                                     stdout=logs[1], stderr=subprocess.STDOUT)
        wait('Q1 running', lambda: has_event('work-start', 'Q1'))
        second_state, second_code = add_and_wake('Q2', 'unused-while-running', token)
        wait('sleep transition', lambda: (root / 'at-sleep-transition').exists())
        third_state, third_code = add_and_wake('Q3', 'wake-2', token)
        duplicate_code, _ = request('POST', '/webhooks/poc-auto-wake', {'dagRunId': 'wake-2'}, token)
        queued_code, queued = request('GET', '/dag-runs/poc-auto-wake/wake-2', token=admin)
        (root / 'release-sleep-transition').touch()
        wait('Q3 done', lambda: item_state('Q3') == 'done', timeout=45)

        def ended(run):
            status, data = request('GET', '/dag-runs/poc-auto-wake/' + run, token=admin)
            return status == 200 and data.get('dagRunDetails', {}).get('statusLabel') in ('succeeded', 'failed', 'aborted')
        wait('both controllers ended', lambda: ended('wake-1') and ended('wake-2'), timeout=30)
        _, r1 = request('GET', '/dag-runs/poc-auto-wake/wake-1', token=admin)
        _, r2 = request('GET', '/dag-runs/poc-auto-wake/wake-2', token=admin)
        d1, d2 = r1['dagRunDetails'], r2['dagRunDetails']
        # Connect to a closed local port to simulate a definite pre-delivery
        # failure. The harness then retries; this is not a crash-recovery proof.
        with socket.socket() as sock:
            sock.bind(('127.0.0.1', 0))
            closed_port = sock.getsockname()[1]
        failure_state, failure_code = add_and_wake('Q4', 'wake-3', token,
                                                   f'http://127.0.0.1:{closed_port}/api/v1')
        retained = item_state('Q4') == 'ready' and db.execute('SELECT state FROM controller').fetchone()[0] == 'unknown'
        db.execute('BEGIN IMMEDIATE')
        db.execute("UPDATE controller SET state='starting' WHERE state='unknown'")
        db.commit()
        retry_code, retry_result = request('POST', '/webhooks/poc-auto-wake', {'dagRunId': 'wake-3'}, token)
        wait('Q4 done after retry', lambda: item_state('Q4') == 'done', timeout=45)
        wait('third controller ended', lambda: ended('wake-3'), timeout=30)
        _, r3 = request('GET', '/dag-runs/poc-auto-wake/wake-3', token=admin)
        d3 = r3['dagRunDetails']
        event_rows = [{'kind': row[0], 'run_id': row[1], 'item': row[2], 'time_ns': row[3]}
                      for row in db.execute('SELECT kind, run_id, item, time_ns FROM event ORDER BY seq')]
        work_rows = [{'id': row[0], 'state': row[1]} for row in db.execute('SELECT id, state FROM work ORDER BY seq')]
        start = {e['item']: e['run_id'] for e in event_rows if e['kind'] == 'work-start'}
        timestamp = lambda value: datetime.fromisoformat(value.replace('Z', '+00:00'))
        checks = {'sleeping_work_triggered_webhook': first_state == 'asleep' and first_code == 200,
                  'starting_work_did_not_trigger_second_controller': starting_state == 'starting' and starting_code is None and start.get('Q0') == 'wake-1',
                  'running_work_did_not_trigger_second_controller': second_state == 'running' and second_code is None and start.get('Q1') == start.get('Q2') == 'wake-1',
                  'transition_work_triggered_queued_wake': third_state == 'stopping' and third_code == 200 and queued_code == 200 and queued.get('dagRunDetails', {}).get('statusLabel') == 'queued',
                  'duplicate_run_id_rejected': duplicate_code == 409,
                  'all_ready_work_completed_once': all(x['state'] == 'done' for x in work_rows) and len(work_rows) == 5 and all(sum(e['kind'] == 'work-start' and e['item'] == x['id'] for e in event_rows) == 1 for x in work_rows),
                  'one_controller_at_a_time': d1['statusLabel'] == d2['statusLabel'] == d3['statusLabel'] == 'succeeded' and timestamp(d1['finishedAt']) <= timestamp(d2['startedAt']) and timestamp(d2['finishedAt']) <= timestamp(d3['startedAt']),
                  'transition_work_ran_in_new_controller': start.get('Q3') == 'wake-2',
                  'pre_delivery_failure_retained_ready_work': failure_state == 'asleep' and failure_code is None and retained,
                  'fixture_retry_delivered_retained_work': retry_code == 200 and retry_result.get('dagRunId') == 'wake-3' and start.get('Q4') == 'wake-3'}
        report = {'probe': 'webhook-automatic-wake', 'dagu_version': version,
                  'scope': 'Isolated single-host Dagu server and scheduler, synthetic SQLite serialization fixture, one-slot Dagu queue and local authenticated webhook. The STOPPING signal queues the successor before the old run ends; the harness retries a definite pre-delivery connection failure. This is a PoC candidate, not an agreed production binding. No crash, ambiguous lost response, distributed workers, external effects or real review.',
                  'checks': checks, 'observations': observations, 'duplicate_webhook_http': duplicate_code,
                  'queued_status': queued.get('dagRunDetails', {}).get('statusLabel'),
                  'runs': [{'id': 'wake-1', 'status': d1['statusLabel'], 'startedAt': d1['startedAt'], 'finishedAt': d1['finishedAt']},
                           {'id': 'wake-2', 'status': d2['statusLabel'], 'startedAt': d2['startedAt'], 'finishedAt': d2['finishedAt']},
                           {'id': 'wake-3', 'status': d3['statusLabel'], 'startedAt': d3['startedAt'], 'finishedAt': d3['finishedAt']}],
                  'work': work_rows, 'events': event_rows}
        (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
        print('Evidence:', root)
        print(json.dumps(checks, indent=2))
        return 0 if all(checks.values()) else 1
    finally:
        for process in (scheduler, server):
            if process is not None:
                process.terminate()
        for process in (scheduler, server):
            if process is not None:
                process.wait(timeout=10)
        for log in logs:
            log.close()
        db.close()


if __name__ == '__main__':
    raise SystemExit(main())

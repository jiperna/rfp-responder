#!/usr/bin/env python3
"""Probe a lost Dagu webhook response and queued-run service restart."""
import argparse
import http.client
import http.server
import json
import os
import secrets
import socket
import subprocess
import threading
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent


def free_port():
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        return sock.getsockname()[1]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dagu', default='dagu')
    p.add_argument('--runs-dir', type=Path, default=HERE / '.runs')
    args = p.parse_args()
    version = subprocess.run([args.dagu, 'version'], check=True, text=True, capture_output=True).stdout.strip()
    if version != '2.32.1':
        p.error('requires Dagu 2.32.1')
    root = (args.runs_dir / ('wake-recovery-' + uuid.uuid4().hex)).resolve()
    home, dags = root / 'home', root / 'home' / 'dags'
    dags.mkdir(parents=True)
    (home / 'config.yaml').write_text('queues:\n  enabled: true\n  config:\n    - name: shared\n      max_active_runs: 1\n')
    dag = dags / 'poc-wake-recovery.yaml'
    yaml = (HERE / 'dags/poc-wake-recovery.yaml').read_text()
    yaml = yaml.replace('  - name: state_dir\n    required: true',
                        '  - name: state_dir\n    default: ' + json.dumps(str(root)), 1)
    dag.write_text(yaml)
    password = secrets.token_urlsafe(24)
    env = dict(os.environ, DAGU_HOME=str(home), DAGU_SKIP_EXAMPLES='true', DAGU_SCHEDULER_PORT='0',
               DAGU_AUTH_MODE='builtin', DAGU_AUTH_BUILTIN_INITIAL_ADMIN_USERNAME='poc-admin',
               DAGU_AUTH_BUILTIN_INITIAL_ADMIN_PASSWORD=password)
    subprocess.run([args.dagu, 'validate', str(dag)], env=env, check=True, capture_output=True)
    port = free_port()
    base = f'http://127.0.0.1:{port}/api/v1'
    log = (root / 'services.log').open('w')
    server, scheduler, proxy = None, None, None
    observations = []

    def request(method, path, body=None, token=None, url_base=None):
        headers = {'Content-Type': 'application/json'}
        if token:
            headers['Authorization'] = 'Bearer ' + token
        data = json.dumps(body).encode() if body is not None else (b'' if method == 'POST' else None)
        req = urllib.request.Request((url_base or base) + path, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=5) as response:
                raw, code = response.read(), response.status
        except urllib.error.HTTPError as error:
            raw, code = error.read(), error.code
        return code, json.loads(raw) if raw else {}

    def login():
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            try:
                code, payload = request('POST', '/auth/login', {'username': 'poc-admin', 'password': password})
                if code == 200 and payload.get('token'):
                    return payload['token']
            except (urllib.error.URLError, ConnectionError):
                pass
            time.sleep(.1)
        raise RuntimeError('local Dagu server did not start')

    def start_server():
        return subprocess.Popen([args.dagu, 'server', '--host', '127.0.0.1', '--port', str(port), '--dags', str(dags)],
                                env=env, stdout=log, stderr=subprocess.STDOUT)

    def start_scheduler():
        return subprocess.Popen([args.dagu, 'scheduler', '--dags', str(dags)], env=env, stdout=log, stderr=subprocess.STDOUT)

    def stop(process):
        if process and process.poll() is None:
            process.terminate()
            process.wait(timeout=10)

    def status(admin):
        code, result = request('GET', '/dag-runs/poc-wake-recovery/wake-known', token=admin)
        return code, result.get('dagRunDetails', {}).get('statusLabel')

    # This local proxy forwards one complete request, reads Dagu's response,
    # then closes the caller connection without returning that response. The
    # proxy records only its HTTP status, never the temporary webhook token.
    class DropResponse(http.server.BaseHTTPRequestHandler):
        upstream_status = None
        def log_message(self, fmt, *values):
            pass
        def do_POST(self):
            length = int(self.headers.get('Content-Length', '0'))
            body = self.rfile.read(length)
            connection = http.client.HTTPConnection('127.0.0.1', port, timeout=5)
            try:
                connection.request('POST', self.path, body, {'Content-Type': 'application/json',
                                   'Authorization': self.headers.get('Authorization', '')})
                response = connection.getresponse()
                type(self).upstream_status = response.status
                response.read()
            finally:
                connection.close()
                self.connection.shutdown(socket.SHUT_RDWR)
                self.connection.close()

    try:
        server = start_server()
        admin = login()
        code, hook = request('POST', '/dags/poc-wake-recovery/webhook', token=admin)
        if code != 201 or not hook.get('token'):
            raise RuntimeError('webhook creation failed: HTTP ' + str(code))
        token = hook['token']
        scheduler = start_scheduler()
        time.sleep(.3)
        if scheduler.poll() is not None:
            raise RuntimeError('scheduler did not start')
        stop(scheduler)
        observations.append({'event': 'scheduler_stopped_before_wake', 'exit': scheduler.returncode})
        scheduler = None

        proxy = http.server.ThreadingHTTPServer(('127.0.0.1', 0), DropResponse)
        proxy_thread = threading.Thread(target=proxy.serve_forever, daemon=True)
        proxy_thread.start()
        lost_error = None
        try:
            request('POST', '/webhooks/poc-wake-recovery', {'dagRunId': 'wake-known'}, token,
                    f'http://127.0.0.1:{proxy.server_port}/api/v1')
        except (urllib.error.URLError, OSError, http.client.RemoteDisconnected) as error:
            lost_error = type(error).__name__
        proxy.shutdown()
        proxy.server_close()
        proxy_thread.join(timeout=10)
        proxy = None
        observations.append({'event': 'lost_response', 'client_error_type': lost_error,
                             'proxy_observed_upstream_http': DropResponse.upstream_status})
        before_code, before = status(admin)
        observations.append({'event': 'before_restart', 'http': before_code, 'status': before})
        stop(server)
        server = start_server()
        admin = login()
        after_code, after = status(admin)
        observations.append({'event': 'after_server_restart', 'http': after_code, 'status': after})
        duplicate_code, _ = request('POST', '/webhooks/poc-wake-recovery', {'dagRunId': 'wake-known'}, token)
        observations.append({'event': 'retry_same_run_id', 'http': duplicate_code})
        scheduler = start_scheduler()
        deadline = time.monotonic() + 30
        final_code, final = None, None
        while time.monotonic() < deadline:
            final_code, final = status(admin)
            if final == 'succeeded':
                break
            time.sleep(.1)
        observations.append({'event': 'after_scheduler_restart', 'http': final_code, 'status': final})
        after_done_code, _ = request('POST', '/webhooks/poc-wake-recovery', {'dagRunId': 'wake-known'}, token)
        lines = (root / 'processed').read_text().splitlines() if (root / 'processed').exists() else []
        history_proc = subprocess.run([args.dagu, 'history', '-f', 'json', 'poc-wake-recovery'],
                                      env=env, text=True, capture_output=True, timeout=20)
        history = json.loads(history_proc.stdout) if history_proc.returncode == 0 else None
        ids = [row['dagRunId'] for row in history] if isinstance(history, list) else []
        checks = {'response_was_lost_after_acceptance': lost_error is not None and DropResponse.upstream_status == 200,
                  'accepted_run_queued_before_restart': before_code == 200 and before == 'queued',
                  'accepted_run_survived_server_restart': after_code == 200 and after == 'queued',
                  'same_id_retry_rejected_without_new_run': duplicate_code == 409,
                  'scheduler_restart_completed_run': final_code == 200 and final == 'succeeded',
                  'same_id_rejected_after_completion': after_done_code == 409,
                  'one_run_and_one_effect': ids == ['wake-known'] and lines == ['wake-known']}
        report = {'probe': 'wake-lost-response-and-service-restart', 'dagu_version': version,
                  'scope': 'Isolated single-host Dagu, synthetic webhook, local response-dropping proxy and graceful server/scheduler stops. Only Dagu accepted-queue recovery and same-ID retry; not abrupt process/power loss, an unaccepted application event, real review, distributed workers or end-to-end application recovery.',
                  'checks': checks, 'observations': observations, 'after_completion_retry_http': after_done_code,
                  'history_run_ids': ids, 'synthetic_effects': lines}
        (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
        print('Evidence:', root)
        print(json.dumps(checks, indent=2))
        return 0 if all(checks.values()) else 1
    finally:
        if proxy is not None:
            proxy.shutdown()
            proxy.server_close()
        stop(scheduler)
        stop(server)
        log.close()


if __name__ == '__main__':
    raise SystemExit(main())

#!/usr/bin/env python3
"""Probe Dagu authentication and role availability with temporary synthetic users."""
import argparse
import json
import os
import secrets
import socket
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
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
    root = (args.runs_dir / ('rbac-' + uuid.uuid4().hex)).resolve()
    root.mkdir(parents=True)
    with tempfile.TemporaryDirectory(prefix='dagu-auth-probe-') as temporary:
        test_home = Path(temporary)
        dags = test_home / 'dags'
        dags.mkdir()
        (dags / 'harmless.yaml').write_text('steps:\n  - id: noop\n    run: echo synthetic\n')
        with socket.socket() as sock:
            sock.bind(('127.0.0.1', 0))
            port = sock.getsockname()[1]
        admin_password, viewer_password = secrets.token_urlsafe(24), secrets.token_urlsafe(24)
        env = dict(os.environ, DAGU_HOME=str(test_home), DAGU_SKIP_EXAMPLES='true', DAGU_AUTH_MODE='builtin',
                   DAGU_AUTH_BUILTIN_INITIAL_ADMIN_USERNAME='synthetic-admin', DAGU_AUTH_BUILTIN_INITIAL_ADMIN_PASSWORD=admin_password)
        cmd = [args.dagu, 'server', '--host', '127.0.0.1', '--port', str(port), '--dags', str(dags)]
        server = subprocess.Popen(cmd, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        base = f'http://127.0.0.1:{port}/api/v1'
        def request(path, method='GET', body=None, token=None):
            headers = {'Content-Type': 'application/json'}
            if token:
                headers['Authorization'] = 'Bearer ' + token
            data = json.dumps(body).encode() if body is not None else None
            req = urllib.request.Request(base + path, data=data, headers=headers, method=method)
            try:
                with urllib.request.urlopen(req, timeout=5) as response:
                    raw = response.read()
                    return response.status, json.loads(raw) if raw else {}
            except urllib.error.HTTPError as error:
                raw = error.read()
                try:
                    payload = json.loads(raw) if raw else {}
                except json.JSONDecodeError:
                    payload = {}
                return error.code, payload
        try:
            for _ in range(60):
                try:
                    login_status, login = request('/auth/login', 'POST', {'username': 'synthetic-admin', 'password': admin_password})
                    if login_status == 200 and login.get('token'):
                        break
                except urllib.error.URLError:
                    pass
                time.sleep(.1)
            else:
                raise RuntimeError('synthetic auth server did not start')
            token = login['token']
            anonymous_status, _ = request('/dags')
            admin_status, _ = request('/dags', token=token)
            license_status, license_data = request('/license/status', token=token)
            create_status, created = request('/users', 'POST', {'username': 'synthetic-viewer', 'password': viewer_password, 'role': 'viewer'}, token)
            viewer_login_status = None
            viewer_role = None
            viewer_start_status = None
            if create_status in (200, 201):
                viewer_login_status, viewer_login = request('/auth/login', 'POST', {'username': 'synthetic-viewer', 'password': viewer_password})
                viewer_role = viewer_login.get('user', {}).get('role')
                if viewer_login.get('token'):
                    viewer_start_status, _ = request('/dags/harmless/start', 'POST', {}, viewer_login['token'])
            report = {'probe': 'rbac-community', 'dagu_version': version,
                      'observations': {'anonymous_read_status': anonymous_status, 'admin_read_status': admin_status,
                                       'license_http_status': license_status, 'community': license_data.get('community'),
                                       'license_valid': license_data.get('valid'), 'viewer_create_status': create_status,
                                       'viewer_create_error': created.get('message') or created.get('error'),
                                       'viewer_login_status': viewer_login_status, 'viewer_effective_role': viewer_role,
                                       'viewer_start_status': viewer_start_status},
                      'checks': {'anonymous_denied': anonymous_status in (401, 403), 'admin_read_allowed': admin_status == 200},
                      'scope': 'partial POC-11: synthetic local users; role/licence capability reported as observed, no real human attribution'}
            report['verdict'] = 'PASS' if all(report['checks'].values()) else 'FAIL'
            (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
            print(json.dumps(report, indent=2))
            print('Evidence:', root)
            return 0 if report['verdict'] == 'PASS' else 1
        finally:
            server.terminate()
            try:
                server.wait(timeout=10)
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait()


if __name__ == '__main__':
    raise SystemExit(main())

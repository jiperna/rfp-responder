#!/usr/bin/env python3
"""Probe Dagu's local read-only sub-run API for machine-readable discovery."""
import argparse
import json
import os
import shlex
import shutil
import socket
import subprocess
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
    root = (args.runs_dir / ('child-api-' + uuid.uuid4().hex)).resolve()
    dags = root / 'home' / 'dags'
    dags.mkdir(parents=True)
    dag = dags / 'poc-child-status.yaml'
    shutil.copyfile(HERE / 'dags/poc-child-status.yaml', dag)
    deep_dag = dags / 'poc-deep-status.yaml'
    shutil.copyfile(HERE / 'dags/poc-deep-status.yaml', deep_dag)
    env = dict(os.environ, DAGU_HOME=str(root / 'home'), DAGU_SKIP_EXAMPLES='true', DAGU_AUTH_MODE='none')
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    base = f'http://127.0.0.1:{port}/api/v1'
    server = subprocess.Popen([args.dagu, 'server', '--host', '127.0.0.1', '--port', str(port), '--dags', str(dags)],
                              env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    parent = None
    observations = []

    def get(label, path):
        try:
            with urllib.request.urlopen(base + path, timeout=5) as response:
                code = response.status
                data = json.loads(response.read())
        except urllib.error.HTTPError as error:
            code = error.code
            data = error.read().decode()
        observations.append({'query': label, 'path': path, 'http': code, 'data': data})
        return code, data

    try:
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            try:
                with urllib.request.urlopen(base + '/dags', timeout=1) as response:
                    if response.status == 200:
                        break
            except (urllib.error.URLError, TimeoutError):
                time.sleep(.1)
        else:
            raise RuntimeError('local test server did not start')
        cmd = [args.dagu, 'start', '--run-id', 'root-run', str(dag), '--',
               'state_dir=' + str(root), 'item_id=Q1']
        parent = subprocess.Popen(cmd, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        marker = root / 'child-identity'
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline and not marker.exists():
            if parent.poll() is not None:
                raise RuntimeError('parent ended before child started')
            time.sleep(.05)
        if not marker.exists():
            raise RuntimeError('child did not start')
        root_id, child_id, item_id = marker.read_text().splitlines()
        path = '/dag-runs/poc-child-status/root-run/sub-dag-runs'
        list_code, listed = get('children-running', path)
        detail_code, detail = get('child-running', path + '/' + child_id)
        stdout, stderr = parent.communicate(timeout=20)
        first_parent_exit = parent.returncode
        observations.append({'query': 'parent-exit', 'exit': parent.returncode, 'stdout': stdout, 'stderr': stderr})
        final_code, final = get('children-completed', path)
        children = listed.get('subRuns', []) if isinstance(listed, dict) else []
        child = next((x for x in children if x.get('dagRunId') == child_id), {})
        completed = final.get('subRuns', []) if isinstance(final, dict) else []
        done = next((x for x in completed if x.get('dagRunId') == child_id), {})
        deep_cmd = [args.dagu, 'start', '--run-id', 'root-deep', str(deep_dag), '--',
                    'state_dir=' + str(root), 'item_id=Q1']
        parent = subprocess.Popen(deep_cmd, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        marker = root / 'deep-child-identity'
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline and not marker.exists():
            if parent.poll() is not None:
                raise RuntimeError('deep parent ended before child started')
            time.sleep(.05)
        if not marker.exists():
            raise RuntimeError('deep child did not start')
        deep_root_id, deep_child_id, deep_item_id = marker.read_text().splitlines()
        scope_id = (root / 'scope-identity').read_text().strip()
        deep_path = '/dag-runs/poc-deep-status/root-deep/sub-dag-runs'
        deep_root_code, deep_root = get('deep-root-children-running', deep_path)
        deep_scope_code, deep_scope = get('deep-scope-children-running', deep_path + '?parentSubDAGRunId=' + scope_id)
        deep_detail_code, deep_detail = get('deep-item-running', deep_path + '/' + deep_child_id)
        stdout, stderr = parent.communicate(timeout=20)
        observations.append({'query': 'deep-parent-exit', 'exit': parent.returncode, 'stdout': stdout, 'stderr': stderr})
        deep_final_code, deep_final = get('deep-scope-children-completed', deep_path + '?parentSubDAGRunId=' + scope_id)
        root_children = deep_root.get('subRuns', []) if isinstance(deep_root, dict) else []
        scope_children = deep_scope.get('subRuns', []) if isinstance(deep_scope, dict) else []
        final_scope_children = deep_final.get('subRuns', []) if isinstance(deep_final, dict) else []
        scope_entry = next((x for x in root_children if x.get('dagRunId') == scope_id), {})
        deep_entry = next((x for x in scope_children if x.get('dagRunId') == deep_child_id), {})
        deep_done = next((x for x in final_scope_children if x.get('dagRunId') == deep_child_id), {})
        checks = {'root_and_item_known': root_id == 'root-run' and item_id == 'Q1',
                  'child_list_found_id': list_code == 200 and bool(child),
                  'child_list_running': str(child.get('statusLabel', '')).lower() == 'running',
                  'child_list_contains_item': 'item_id=Q1' in shlex.split(str(child.get('params', ''))),
                  'child_detail_available': detail_code == 200 and isinstance(detail, dict) and 'dagRunDetails' in detail,
                  'child_list_completed': final_code == 200 and str(done.get('statusLabel', '')).lower() == 'succeeded',
                  'parent_completed': first_parent_exit == 0,
                  'deep_identity_bound': deep_root_id == 'root-deep' and deep_item_id == 'Q1',
                  'deep_scope_found': deep_root_code == 200 and bool(scope_entry),
                  'deep_item_found_running': deep_scope_code == 200 and str(deep_entry.get('statusLabel', '')).lower() == 'running' and 'item_id=Q1' in shlex.split(str(deep_entry.get('params', ''))),
                  'deep_item_detail_available': deep_detail_code == 200 and isinstance(deep_detail, dict) and 'dagRunDetails' in deep_detail,
                  'deep_item_completed': deep_final_code == 200 and str(deep_done.get('statusLabel', '')).lower() == 'succeeded',
                  'deep_parent_completed': parent.returncode == 0}
        report = {'probe': 'child-status-rest', 'dagu_version': version,
                  'scope': 'Isolated unauthenticated loopback-only synthetic test server; read-only endpoint, known roots, one child and a two-level nested child. No real deployment auth, repeated children, consistency or pagination testing.',
                  'checks': checks, 'observations': observations}
        (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
        print('Evidence:', root)
        print(json.dumps(checks, indent=2))
        return 0 if all(checks.values()) else 1
    finally:
        if parent is not None and parent.poll() is None:
            parent.terminate()
            parent.communicate(timeout=10)
        server.terminate()
        server.wait(timeout=10)


if __name__ == '__main__':
    raise SystemExit(main())

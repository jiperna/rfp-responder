#!/usr/bin/env python3
"""Probe actual Dagu child-run lookup by label and by root/child IDs."""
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
    root = (args.runs_dir / ('child-status-' + uuid.uuid4().hex)).resolve()
    root.mkdir(parents=True)
    dag = HERE / 'dags/poc-child-status.yaml'
    env = dict(os.environ, DAGU_HOME=str(root / 'home'), DAGU_SKIP_EXAMPLES='true')
    subprocess.run([args.dagu, 'validate', str(dag)], env=env, check=True, capture_output=True)
    observations = []

    def query(label, cmd):
        proc = subprocess.run(cmd, env=env, text=True, capture_output=True, timeout=20)
        try:
            data = json.loads(proc.stdout)
        except json.JSONDecodeError:
            data = None
        observations.append({'query': label, 'command': cmd, 'exit': proc.returncode,
                             'data': data, 'stdout': proc.stdout, 'stderr': proc.stderr})
        return proc, data

    cmd = [args.dagu, 'start', '--run-id', 'root-run', str(dag), '--',
           'state_dir=' + str(root), 'item_id=Q1']
    proc = subprocess.Popen(cmd, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        marker = root / 'child-identity'
        until = time.monotonic() + 15
        while time.monotonic() < until and not marker.exists():
            if proc.poll() is not None:
                raise RuntimeError('parent ended before child started: ' + proc.communicate()[1])
            time.sleep(.05)
        if not marker.exists():
            raise RuntimeError('child did not start')
        root_id, child_id, item_id = marker.read_text().splitlines()
        _, root_running = query('root-running', [args.dagu, 'status', '--run-id', root_id, '-f', 'json', 'poc-child-status'])
        recursive, _ = query('recursive-text', [args.dagu, 'status', '--run-id', root_id, '--recursive-output', 'poc-child-status'])
        _, history = query('label-running', [args.dagu, 'history', '--labels', 'item=Q1', '--status', 'running', '-f', 'json'])
        _, all_history = query('all-running', [args.dagu, 'history', '--status', 'running', '-f', 'json'])
        known_cmd = [args.dagu, 'status', '--run-id', root_id, '--sub-run-id', child_id, '-f', 'json', 'poc-child-status']
        known_proc, child_running = query('known-child-running', known_cmd)
        direct_proc, _ = query('child-id-as-root-id', [args.dagu, 'status', '--run-id', child_id, '-f', 'json', 'poc-status-child'])
        stdout, stderr = proc.communicate(timeout=20)
        observations.append({'query': 'parent-exit', 'command': cmd, 'exit': proc.returncode, 'stdout': stdout, 'stderr': stderr})
        _, child_done = query('known-child-completed', known_cmd)
        _, root_done = query('root-completed', [args.dagu, 'status', '--run-id', root_id, '-f', 'json', 'poc-child-status'])
        _, history_done = query('label-running-after-completion', [args.dagu, 'history', '--labels', 'item=Q1', '--status', 'running', '-f', 'json'])
    finally:
        if proc.poll() is None:
            proc.terminate()
            proc.communicate(timeout=10)
    ids = {x.get('dagRunId') for x in history} if isinstance(history, list) else set()
    all_ids = {x.get('dagRunId') for x in all_history} if isinstance(all_history, list) else set()
    findings = {'root_id': root_id, 'child_id': child_id, 'item_id': item_id,
                'label_history_returns_child': child_id in ids,
                'all_history_returns_child': child_id in all_ids,
                'recursive_text_contains_child_id': child_id in recursive.stdout,
                'child_id_alone_query_exit': direct_proc.returncode,
                'root_status': root_running.get('status') if isinstance(root_running, dict) else None,
                'child_status': child_running.get('status') if isinstance(child_running, dict) else None,
                'child_final_status': child_done.get('status') if isinstance(child_done, dict) else None,
                'root_final_status': root_done.get('status') if isinstance(root_done, dict) else None}
    checks = {'identity_bound': root_id == 'root-run' and item_id == 'Q1' and child_id != root_id,
              'root_running': findings['root_status'] == 'running',
              'known_child_running': known_proc.returncode == 0 and findings['child_status'] == 'running',
              'known_child_after_completion': findings['child_final_status'] == 'succeeded',
              'root_completed': proc.returncode == 0 and findings['root_final_status'] == 'succeeded',
              'history_queries_returned_json': isinstance(history, list) and isinstance(all_history, list) and isinstance(history_done, list)}
    report = {'probe': 'child-status-lookup', 'dagu_version': version,
              'scope': 'One local synchronous dag.run child with static label and child-written ID marker. Not recursive discovery, repeat iterations, distributed workers, stale history, or application review.',
              'findings': findings, 'checks': checks, 'observations': observations}
    (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print('Evidence:', root)
    print(json.dumps({'findings': findings, 'checks': checks}, indent=2))
    return 0 if all(checks.values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())

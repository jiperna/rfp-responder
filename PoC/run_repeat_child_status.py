#!/usr/bin/env python3
"""Probe nested repeated Dagu child discovery before and after a failed-run retry."""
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
    version = subprocess.run([args.dagu, 'version'], check=True, text=True, capture_output=True).stdout.strip()
    if version != '2.32.1':
        p.error('requires Dagu 2.32.1')
    root = (args.runs_dir / ('repeat-child-status-' + uuid.uuid4().hex)).resolve()
    dags = root / 'home' / 'dags'
    dags.mkdir(parents=True)
    dag = dags / 'poc-repeat-status.yaml'
    shutil.copyfile(HERE / 'dags/poc-repeat-status.yaml', dag)
    env = dict(os.environ, DAGU_HOME=str(root / 'home'), DAGU_SKIP_EXAMPLES='true', DAGU_AUTH_MODE='none')
    subprocess.run([args.dagu, 'validate', str(dag)], env=env, check=True, capture_output=True)
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    base = f'http://127.0.0.1:{port}/api/v1'
    server = subprocess.Popen([args.dagu, 'server', '--host', '127.0.0.1', '--port', str(port), '--dags', str(dags)],
                              env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    processes = []
    observations = []

    def get(label, path):
        try:
            with urllib.request.urlopen(base + path, timeout=5) as response:
                code = response.status
                data = json.loads(response.read())
        except urllib.error.HTTPError as error:
            code = error.code
            data = json.loads(error.read())
        observations.append({'query': label, 'path': path, 'http': code, 'data': data})
        return data

    def starts(state):
        path = state / 'starts.jsonl'
        return [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []

    def wait_start(state, item, count, proc):
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            found = [x for x in starts(state) if x['item'] == item]
            if len(found) >= count:
                return found[-1]
            if proc.poll() is not None:
                raise RuntimeError(f'{item} did not start: {proc.communicate()[1]}')
            time.sleep(.05)
        raise RuntimeError(f'timed out waiting for {item}')

    def snapshot(label, run_id):
        path = f'/dag-runs/poc-repeat-status/{run_id}/sub-dag-runs'
        iterations = get(label + '-iterations', path).get('subRuns', [])
        items = []
        for iteration in iterations:
            ident = iteration['dagRunId']
            children = get(label + '-item', path + '?parentSubDAGRunId=' + ident).get('subRuns', [])
            for child in children:
                items.append({'iteration_id': ident, **child})
        return {'iterations': iterations, 'items': items}

    def launch(run_id, state, fault):
        state.mkdir()
        cmd = [args.dagu, 'start', '--run-id', run_id, str(dag), '--',
               'state_dir=' + str(state), 'helper=' + str(HERE / 'repeat_status_step.py'), 'fault=' + fault]
        proc = subprocess.Popen(cmd, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        processes.append(proc)
        return proc

    def finish(label, proc):
        stdout, stderr = proc.communicate(timeout=30)
        observations.append({'query': label, 'exit': proc.returncode, 'stdout': stdout, 'stderr': stderr})
        return proc.returncode

    def find_item(snap, item, status=None):
        return [x for x in snap['items'] if 'item_id=' + item in shlex.split(x.get('params', ''))
                and (status is None or x.get('statusLabel', '').lower() == status)]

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
            raise RuntimeError('test server did not start')
        normal_state = root / 'normal'
        normal = launch('normal', normal_state, 'none')
        active_identity = wait_start(normal_state, 'Q2', 1, normal)
        live = snapshot('normal-live', 'normal')
        normal_exit = finish('normal-exit', normal)
        completed = snapshot('normal-completed', 'normal')

        fault_state = root / 'fault'
        fault = launch('fault', fault_state, 'fail-once')
        failed_identity = wait_start(fault_state, 'Q2', 1, fault)
        fault_exit = finish('fault-exit', fault)
        failed = snapshot('fault-completed', 'fault')
        retry = subprocess.Popen([args.dagu, 'retry', '--run-id', 'fault', str(dag)], env=env,
                                 text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        processes.append(retry)
        retry_identity = wait_start(fault_state, 'Q2', 2, retry)
        retry_live = snapshot('retry-live', 'fault')
        failed_detail = get('failed-child-during-retry', '/dag-runs/poc-repeat-status/fault/sub-dag-runs/' + failed_identity['child'])
        retry_exit = finish('retry-exit', retry)
        retried = snapshot('retry-completed', 'fault')
        failed_detail_after = get('failed-child-after-retry', '/dag-runs/poc-repeat-status/fault/sub-dag-runs/' + failed_identity['child'])
        checks = {'normal_previous_Q1_found': bool(find_item(live, 'Q1', 'succeeded')),
                  'normal_active_Q2_found': any(x['dagRunId'] == active_identity['child'] for x in find_item(live, 'Q2', 'running')),
                  'normal_both_completed': normal_exit == 0 and bool(find_item(completed, 'Q1', 'succeeded')) and bool(find_item(completed, 'Q2', 'succeeded')),
                  'fault_injected': fault_exit != 0,
                  'failed_Q2_found': any(x['dagRunId'] == failed_identity['child'] for x in find_item(failed, 'Q2', 'failed')),
                  'retry_active_Q2_found': any(x['dagRunId'] == retry_identity['child'] for x in find_item(retry_live, 'Q2', 'running')),
                  'retry_completed': retry_exit == 0 and bool(find_item(retried, 'Q2', 'succeeded')),
                  'old_failed_child_queryable_after_retry': failed_detail_after.get('dagRunDetails', {}).get('statusLabel', '').lower() == 'failed'}
        report = {'probe': 'repeated-nested-child-status', 'dagu_version': version,
                  'scope': 'Isolated unauthenticated loopback test server; one repeated root-to-iteration-to-item flow and one explicit retry after a synthetic child failure. Not process crash, network partition, distributed workers, application admission or human review.',
                  'checks': checks, 'active_identity': active_identity, 'failed_identity': failed_identity,
                  'retry_identity': retry_identity,
                  'findings': {'old_failed_child_in_live_listing': any(x['dagRunId'] == failed_identity['child'] for x in retry_live['items']),
                               'old_failed_child_in_final_listing': any(x['dagRunId'] == failed_identity['child'] for x in retried['items']),
                               'old_failed_child_detail_during_retry': failed_detail,
                               'old_failed_child_detail_after_retry': failed_detail_after},
                  'snapshots': {'normal_live': live, 'normal_completed': completed,
                    'fault_completed': failed, 'retry_live': retry_live, 'retry_completed': retried}, 'observations': observations}
        (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
        print('Evidence:', root)
        print(json.dumps({'checks': checks, 'failed_identity': failed_identity, 'retry_identity': retry_identity}, indent=2))
        return 0 if all(checks.values()) else 1
    finally:
        for process in processes:
            if process.poll() is None:
                process.terminate()
                process.communicate(timeout=10)
        server.terminate()
        server.wait(timeout=10)


if __name__ == '__main__':
    raise SystemExit(main())

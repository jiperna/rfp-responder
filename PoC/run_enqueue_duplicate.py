#!/usr/bin/env python3
"""Observe duplicate enqueues for the same request from different Dagu runs."""
import argparse
import json
import os
import shutil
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
    root = (args.runs_dir / ('enqueue-duplicate-' + uuid.uuid4().hex)).resolve()
    dags = root / 'home' / 'dags'
    dags.mkdir(parents=True)
    for name in ('poc-enqueue.yaml', 'poc-review.yaml'):
        shutil.copyfile(HERE / 'dags' / name, dags / name)
    env = dict(os.environ, DAGU_HOME=str(root / 'home'), DAGU_SCHEDULER_PORT='0', DAGU_SKIP_EXAMPLES='true')
    scheduler_cmd = [args.dagu, 'scheduler', '--dags', str(dags)]
    runs = []
    with (root / 'scheduler.log').open('w') as log:
        scheduler = subprocess.Popen(scheduler_cmd, env=env, stdout=log, stderr=subprocess.STDOUT)
        try:
            for run_id in ('parent-one', 'parent-two'):
                metadata, marker = root / (run_id + '.json'), root / (run_id + '.txt')
                cmd = [args.dagu, 'start', '--recursive-output', '--run-id', run_id, str(dags / 'poc-enqueue.yaml'), '--', f'metadata={metadata}', f'marker={marker}']
                proc = subprocess.run(cmd, env=env, text=True, capture_output=True, timeout=30)
                (root / (run_id + '.stdout.log')).write_text(proc.stdout)
                (root / (run_id + '.stderr.log')).write_text(proc.stderr)
                data = json.loads(metadata.read_text()) if metadata.exists() else {}
                runs.append({'command': cmd, 'exit': proc.returncode, 'enqueue': data})
            history = []
            deadline = time.monotonic() + 10
            while time.monotonic() < deadline:
                proc = subprocess.run([args.dagu, 'history', '-f', 'json', 'poc-review'], env=env, text=True, capture_output=True)
                if proc.returncode == 0:
                    history = json.loads(proc.stdout)
                    if len(history) >= 2:
                        break
                time.sleep(.2)
            ids = [r['enqueue'].get('dagRunId') for r in runs]
            checks = {'parents_succeeded': all(r['exit'] == 0 for r in runs),
                      'same_request': all('AP-1' in r['enqueue'].get('params', '') for r in runs),
                      'distinct_review_runs': len(set(ids)) == 2 and None not in ids,
                      'both_in_history': set(ids).issubset({r['dagRunId'] for r in history})}
            report = {'probe': 'cross-run-enqueue-duplication', 'dagu_version': version, 'runs': runs, 'history': history,
                      'checks': checks, 'verdict': 'PASS' if all(checks.values()) else 'FAIL',
                      'finding': 'Different parent runs enqueued distinct native review runs for the same synthetic request.',
                      'scope': 'Dagu behavior only; an application reconciliation strategy is not tested'}
            (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
            print(json.dumps(report, indent=2))
            print('Evidence:', root)
            return 0 if all(checks.values()) else 1
        finally:
            scheduler.terminate()
            scheduler.wait(timeout=10)


if __name__ == '__main__':
    raise SystemExit(main())

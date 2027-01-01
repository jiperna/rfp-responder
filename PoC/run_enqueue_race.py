#!/usr/bin/env python3
"""Race explicit Dagu enqueue IDs; synthetic data, isolated Dagu homes."""
import argparse
import concurrent.futures
import json
import os
import shlex
import shutil
import subprocess
import threading
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dagu', default='dagu')
    p.add_argument('--runs-dir', type=Path, default=HERE / '.runs')
    p.add_argument('--rounds', type=int, default=8)
    args = p.parse_args()
    version = subprocess.run([args.dagu, 'version'], check=True, text=True, capture_output=True).stdout.strip()
    if version != '2.32.1':
        p.error('requires Dagu 2.32.1')
    root = (args.runs_dir / ('enqueue-race-' + uuid.uuid4().hex)).resolve()
    rounds = []
    for i in range(args.rounds):
        home = root / str(i) / 'home'
        dags = home / 'dags'
        dags.mkdir(parents=True)
        dag = dags / 'poc-bound-review.yaml'
        shutil.copyfile(HERE / 'dags/poc-bound-review.yaml', dag)
        env = dict(os.environ, DAGU_HOME=str(home), DAGU_SKIP_EXAMPLES='true')
        # Initialize Dagu's files before the race so that only enqueue is contested.
        subprocess.run([args.dagu, 'validate', str(dag)], env=env, check=True, capture_output=True)
        barrier = threading.Barrier(2)
        def launch(candidate):
            cmd = [args.dagu, 'enqueue', '--run-id', 'AP-1', str(dag), '--',
                   'request_id=AP-1', f'candidate={candidate}', 'revision=1', 'base=B1']
            barrier.wait(timeout=10)
            result = subprocess.run(cmd, env=env, text=True, capture_output=True, timeout=30)
            return {'candidate': candidate, 'exit': result.returncode, 'stdout': result.stdout, 'stderr': result.stderr}
        # Alternate exact-duplicate and conflicting-payload races.
        candidates = ('C1', 'C1' if i % 2 == 0 else 'C2')
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(launch, candidate) for candidate in candidates]
            attempts = [f.result() for f in futures]
        result = subprocess.run([args.dagu, 'history', '-f', 'json', 'poc-bound-review'], env=env,
                                text=True, capture_output=True, timeout=30)
        try:
            history = json.loads(result.stdout) if result.returncode == 0 else None
        except json.JSONDecodeError:
            history = None
        winners = [a for a in attempts if a['exit'] == 0]
        losers = [a for a in attempts if a['exit'] != 0]
        passed = (len(winners) == len(losers) == 1 and 'already exists' in losers[0]['stderr']
                  and isinstance(history, list) and len(history) == 1
                  and history[0]['dagRunId'] == 'AP-1'
                  and shlex.split(history[0]['params']) == ['request_id=AP-1',
                      'candidate=' + winners[0]['candidate'], 'revision=1', 'base=B1'])
        rounds.append({'round': i, 'case': 'same' if i % 2 == 0 else 'conflict', 'pass': passed,
                       'attempts': attempts, 'history_exit': result.returncode,
                       'history_stderr': result.stderr, 'history': history})
    report = {'probe': 'concurrent-explicit-enqueue', 'dagu_version': version,
              'scope': 'Independent concurrent CLI processes, synthetic payloads; not native dag.enqueue or production safety.',
              'rounds': rounds, 'verdict': 'PASS' if all(r['pass'] for r in rounds) else 'FAIL'}
    root.mkdir(parents=True, exist_ok=True)
    (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print('Evidence:', root)
    for item in rounds:
        print(item['round'], item['case'], 'exit codes:', [a['exit'] for a in item['attempts']],
              'history:', [(h.get('dagRunId'), h.get('status'), h.get('params')) for h in (item['history'] or [])])
    return 0 if all(r['pass'] for r in rounds) else 1


if __name__ == '__main__':
    raise SystemExit(main())

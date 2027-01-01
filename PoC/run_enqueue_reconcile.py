#!/usr/bin/env python3
"""Probe explicit-ID crash recovery with separate synthetic launcher processes."""
import argparse
import json
import os
import shlex
import shutil
import sqlite3
import subprocess
import sys
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
VALUES = ['request_id=AP-1', 'candidate=C1', 'revision=1', 'base=B1']


def worker(args):
    db = sqlite3.connect(args.db, timeout=30)
    env = dict(os.environ, DAGU_HOME=args.home, DAGU_SKIP_EXAMPLES='true')
    if args.fault == 'before':
        os._exit(76)
    cmd = [args.dagu, 'enqueue', '--run-id', 'AP-1', args.dag, '--'] + VALUES
    enqueue = subprocess.run(cmd, env=env, text=True, capture_output=True, timeout=30)
    if args.fault == 'after' and enqueue.returncode == 0:
        os._exit(77)
    query = subprocess.run([args.dagu, 'history', '-f', 'json', 'poc-bound-review'], env=env,
                           text=True, capture_output=True, timeout=30)
    if query.returncode:
        return 2
    history = [item for item in json.loads(query.stdout) if item['dagRunId'] == 'AP-1']
    # Check the whole argument list, not just the ID or a substring. This fixture
    # deliberately uses simple tokens; production parameter semantics are open.
    if len(history) != 1 or shlex.split(history[0]['params']) != VALUES:
        return 3
    db.execute('BEGIN IMMEDIATE')
    request = db.execute('SELECT state, run_id FROM request WHERE id=?', ('AP-1',)).fetchone()
    if request is None or request[0] != 'current' or request[1] not in (None, 'AP-1'):
        db.rollback()
        return 4
    db.execute('UPDATE request SET run_id=? WHERE id=?', ('AP-1', 'AP-1'))
    db.commit()
    return 0


def main(args):
    version = subprocess.run([args.dagu, 'version'], check=True, capture_output=True, text=True).stdout.strip()
    if version != '2.32.1':
        raise ValueError('requires Dagu 2.32.1')
    root = (Path(args.runs_dir) / ('enqueue-reconcile-' + uuid.uuid4().hex)).resolve()
    cases = []
    for case in ('before', 'after', 'conflict_candidate', 'conflict_revision', 'conflict_base', 'stale'):
        home = root / case / 'home'
        dag = home / 'dags' / 'poc-bound-review.yaml'
        dag.parent.mkdir(parents=True)
        shutil.copyfile(HERE / 'dags/poc-bound-review.yaml', dag)
        dbpath = root / case / 'fixture.sqlite'
        with sqlite3.connect(dbpath) as db:
            db.execute('CREATE TABLE request (id TEXT PRIMARY KEY, state TEXT NOT NULL, run_id TEXT)')
            db.execute('INSERT INTO request VALUES (?, ?, NULL)', ('AP-1', 'current'))
        env = dict(os.environ, DAGU_HOME=str(home), DAGU_SKIP_EXAMPLES='true')
        subprocess.run([args.dagu, 'validate', str(dag)], env=env, check=True, capture_output=True)
        base = [sys.executable, str(Path(__file__).resolve()), '--worker', '--dagu', args.dagu,
                '--home', str(home), '--dag', str(dag), '--db', str(dbpath)]
        outputs = []
        if case in ('before', 'after'):
            outputs.append(subprocess.run(base + ['--fault', case], capture_output=True, text=True).returncode)
        elif case.startswith('conflict_'):
            other = VALUES.copy()
            index = {'conflict_candidate': 1, 'conflict_revision': 2, 'conflict_base': 3}[case]
            other[index] = other[index].split('=')[0] + '=OTHER'
            subprocess.run([args.dagu, 'enqueue', '--run-id', 'AP-1', str(dag), '--'] + other,
                           env=env, check=True, capture_output=True)
        elif case == 'stale':
            with sqlite3.connect(dbpath) as db:
                db.execute("UPDATE request SET state='superseded'")
        outputs.append(subprocess.run(base, capture_output=True, text=True).returncode)
        with sqlite3.connect(dbpath) as db:
            row = db.execute('SELECT state, run_id FROM request').fetchone()
        history = json.loads(subprocess.run([args.dagu, 'history', '-f', 'json', 'poc-bound-review'],
                                            env=env, check=True, text=True, capture_output=True).stdout)
        expected = {'before': [76, 0], 'after': [77, 0], 'conflict_candidate': [3],
                    'conflict_revision': [3], 'conflict_base': [3], 'stale': [4]}[case]
        # A stale request must not launch review at all, even if correlation is refused.
        expected_count = 0 if case == 'stale' else 1
        passed = outputs == expected and len(history) == expected_count and (row[1] == 'AP-1') == (case in ('before', 'after'))
        cases.append({'case': case, 'exits': outputs, 'request': row, 'history': history, 'pass': passed})
    report = {'probe': 'explicit-enqueue-replacement-process', 'dagu_version': version,
              'scope': 'Synthetic local SQLite and replacement CLI process; not Dagu parent runs, protected authority, or production durability.',
              'cases': cases}
    (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print('Evidence:', root)
    for case in cases:
        print(case['case'], 'PASS' if case['pass'] else 'FAIL', case['exits'])
    return 0 if all(case['pass'] for case in cases) else 1


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dagu', default='dagu')
    parser.add_argument('--runs-dir', default=str(HERE / '.runs'))
    parser.add_argument('--worker', action='store_true')
    parser.add_argument('--home')
    parser.add_argument('--dag')
    parser.add_argument('--db')
    parser.add_argument('--fault', choices=('before', 'after'))
    args = parser.parse_args()
    raise SystemExit(worker(args) if args.worker else main(args))

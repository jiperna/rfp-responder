#!/usr/bin/env python3
"""Synthetic shared ready pool and sleep transition for the Dagu wake probe."""
import json
import os
import sqlite3
import sys
import time
from pathlib import Path

mode, directory, *args = sys.argv[1:]
root = Path(directory)
db = sqlite3.connect(root / 'fixture.sqlite', timeout=20, isolation_level=None)
db.execute('PRAGMA busy_timeout=20000')


def event(kind, run_id, item=None):
    db.execute('INSERT INTO event(kind, run_id, item, time_ns) VALUES (?, ?, ?, ?)',
               (kind, run_id, item, time.time_ns()))


if mode == 'begin':
    run_id = args[0]
    db.execute('BEGIN IMMEDIATE')
    db.execute("UPDATE controller SET state='running'")
    event('begin', run_id)
    db.commit()
elif mode == 'query':
    run_id = args[0]
    db.execute('BEGIN IMMEDIATE')
    row = db.execute("SELECT id FROM work WHERE state='ready' ORDER BY seq LIMIT 1").fetchone()
    if row:
        item = row[0]
        db.execute("UPDATE work SET state='working' WHERE id=?", (item,))
        event('selected', run_id, item)
        route, done = 'work', 'false'
    else:
        item, route, done = 'none', 'empty', 'true'
        db.execute("UPDATE controller SET state='stopping'")
        event('stopping', run_id)
    db.commit()
    if route == 'empty' and (root / 'pause-on-empty').exists():
        (root / 'at-sleep-transition').touch()
        deadline = time.monotonic() + 30
        while not (root / 'release-sleep-transition').exists():
            if time.monotonic() >= deadline:
                raise SystemExit('sleep transition barrier timed out')
            time.sleep(.05)
        (root / 'pause-on-empty').unlink(missing_ok=True)
    with open(os.environ['DAGU_OUTPUT_FILE'], 'a') as out:
        out.write(f'route={route}\nitem={item}\ndone={done}\n')
elif mode == 'work':
    run_id, item = args
    db.execute('BEGIN IMMEDIATE')
    event('work-start', run_id, item)
    db.commit()
    time.sleep(2)
    db.execute('BEGIN IMMEDIATE')
    db.execute("UPDATE work SET state='done' WHERE id=?", (item,))
    event('work-done', run_id, item)
    db.commit()
elif mode == 'finish':
    run_id = args[0]
    db.execute('BEGIN IMMEDIATE')
    db.execute("UPDATE controller SET state='asleep' WHERE state='stopping'")
    event('finish', run_id)
    db.commit()
else:
    raise SystemExit('unknown fixture command')

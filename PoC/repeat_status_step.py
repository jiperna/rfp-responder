#!/usr/bin/env python3
"""Synthetic two-item selector and fault for repeated child-status probes."""
import json
import os
import sys
import time
from pathlib import Path

mode, directory, *args = sys.argv[1:]
root = Path(directory)
if mode == 'select':
    first_done = (root / 'first-done').exists()
    item = 'Q2' if first_done else 'Q1'
    with open(os.environ['DAGU_OUTPUT_FILE'], 'a') as out:
        out.write(f'item_id={item}\ndone={str(first_done).lower()}\n')
elif mode == 'work':
    item, fault, root_id, child_id, attempt_id = args
    record = {'item': item, 'root': root_id, 'child': child_id, 'attempt': attempt_id}
    with (root / 'starts.jsonl').open('a') as out:
        out.write(json.dumps(record) + '\n')
    time.sleep(2 if item == 'Q1' else 7)
    if item == 'Q2' and fault == 'fail-once' and not (root / 'failed-once').exists():
        (root / 'failed-once').touch()
        raise SystemExit(42)
    if item == 'Q1':
        (root / 'first-done').touch()
else:
    raise SystemExit('unknown mode')

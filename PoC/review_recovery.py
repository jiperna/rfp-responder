#!/usr/bin/env python3
"""Synthetic request persistence and native enqueue correlation, one operation at a time."""
import json
import os
import sys
from pathlib import Path
from review_store import Reviews, candidate_digest

root = Path(os.environ['POC_STATE_DIR'])
store = Reviews(root / 'reviews.sqlite')
try:
    fault = os.environ.get('POC_FAULT', 'before_enqueue')
    if fault not in {'before_enqueue', 'after_enqueue'}:
        raise ValueError('unknown fault')
    if sys.argv[1] == 'ensure':
        content = {'answer': 'synthetic'}
        digest = candidate_digest(content)
        current = store.db.execute('SELECT revision,base,digest FROM candidate WHERE id=?', ('C1',)).fetchone()
        if current is None:
            store.stage('C1', 1, 'SNAP1', content)
        elif current != (1, 'SNAP1', digest):
            raise ValueError('candidate recovery conflict')
        store.ensure_request('AP1', 'C1', 1, 'SNAP1', digest)
        marker = root / 'crash-before-enqueue'
        if fault == 'before_enqueue' and not marker.exists():
            marker.write_text('request saved before injected exit\n')
            store.close()
            os._exit(75)
    elif sys.argv[1] == 'bind':
        metadata = json.loads(os.environ['RUN_META'])
        if metadata.get('name') != 'poc-review' or not metadata.get('dagRunId'):
            raise ValueError('invalid Dagu enqueue metadata')
        marker = root / 'crash-after-enqueue'
        if fault == 'after_enqueue' and not marker.exists():
            marker.write_text('review enqueued before injected exit\n')
            store.close()
            os._exit(75)
        store.bind_run('AP1', metadata['dagRunId'])
    else:
        raise ValueError('unknown operation')
finally:
    store.close()

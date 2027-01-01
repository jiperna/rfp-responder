#!/usr/bin/env python3
"""Synthetic foundation/consumer milestone operations; Dagu owns dispatch."""
import json
import os
import sys
from pathlib import Path
from wire import atomic_json

root = Path(os.environ['POC_STATE_DIR'])
path = root / 'foundation.json'
op = sys.argv[1]
state = json.loads(path.read_text()) if path.exists() else {}
status = 'success'
if op == 'initialize':
    if state:
        raise ValueError('already initialized')
    state = {'producer': {'baseline': {'id': 'BC-P', 'revision': 1, 'state': 'reviewed', 'sources': ['SRC-P', 'SRC-SHARED']}, 'open_members': ['P-Q1']},
             'local_sources': ['SRC-SHARED', 'SRC-C'], 'consumer_candidate': None, 'consumer_published': None, 'independent_done': False, 'trace': []}
elif op == 'bind-consumer':
    baseline = state['producer']['baseline']
    if baseline['state'] != 'reviewed':
        raise ValueError('current foundation baseline required')
    ordered = list(dict.fromkeys(baseline['sources'] + state['local_sources']))
    provenance = {source: [kind for kind, values in [('upstream', baseline['sources']), ('local', state['local_sources'])] if source in values] for source in ordered}
    state['consumer_candidate'] = {'upstream': {'id': baseline['id'], 'revision': baseline['revision']}, 'sources': ordered, 'provenance': provenance}
elif op == 'change-foundation':
    state['producer']['baseline'] = {'id': 'BC-P', 'revision': 2, 'state': 'reviewed', 'sources': ['SRC-P-NEW', 'SRC-SHARED']}
elif op == 'publish-consumer':
    candidate = state['consumer_candidate']
    current = state['producer']['baseline']
    if not candidate or candidate['upstream'] != {'id': current['id'], 'revision': current['revision']} or current['state'] != 'reviewed':
        status = 'stale_input'
    else:
        state['consumer_published'] = candidate
elif op == 'independent':
    state['independent_done'] = True
else:
    raise ValueError('unknown operation')
state['trace'].append({'operation': op, 'status': status, 'producer_open': bool(state['producer']['open_members']),
                       'candidate': state['consumer_candidate'], 'published': state['consumer_published'],
                       'dagu_run_id': os.environ.get('DAG_RUN_ID', 'unknown')})
atomic_json(path, state)
if op == 'publish-consumer':
    with open(os.environ['DAGU_OUTPUT_FILE'], 'a') as output:
        output.write('status=' + status + '\n')

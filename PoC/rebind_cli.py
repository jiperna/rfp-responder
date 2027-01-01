#!/usr/bin/env python3
"""Synthetic stale-base check, explicit rebind and publication operations."""
import json
import os
import sys
from pathlib import Path
from ledger import Ledger
from wire import atomic_json

root = Path(os.environ['POC_STATE_DIR'])
op = sys.argv[1]
store = Ledger(root / 'ledger')
try:
    if op == 'initialize':
        epoch = store.admit('controller')
        store.publish('controller', epoch, 'prior', 'GENESIS', {'answer': 'prior'})
        atomic_json(root / 'stale-request.json', {'attempt': 'A1', 'key': 'K1', 'epoch': epoch, 'base': 'GENESIS'})
    elif op in {'attempt-stale', 'attempt-rebound'}:
        prefix = 'stale' if op == 'attempt-stale' else 'rebound'
        request = json.loads((root / (prefix + '-request.json')).read_text())
        current = store.get('pointer')
        if request['base'] != current:
            result = {'status': 'stale_input', 'next_action': 'rebind_required', 'attempt': request['attempt']}
        else:
            with (root / 'model-calls').open('a') as calls:
                calls.write(request['attempt'] + '\n')
            snapshot = store.publish('controller', request['epoch'], request['key'], request['base'], {'answer': 'rebound'})
            result = {'status': 'success', 'snapshot': snapshot, 'attempt': request['attempt']}
        atomic_json(root / (prefix + '-result.json'), result)
        with open(os.environ['DAGU_OUTPUT_FILE'], 'a') as output:
            output.write('status=' + result['status'] + '\n')
    elif op == 'rebind':
        previous = json.loads((root / 'stale-result.json').read_text())
        if previous.get('status') != 'stale_input' or previous.get('next_action') != 'rebind_required':
            raise ValueError('rebind requires stale result')
        old = json.loads((root / 'stale-request.json').read_text())
        atomic_json(root / 'rebound-request.json', {'attempt': 'A2', 'key': 'K2', 'epoch': old['epoch'], 'base': store.get('pointer')})
    else:
        raise ValueError('unknown operation')
finally:
    store.close()

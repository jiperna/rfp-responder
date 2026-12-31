#!/usr/bin/env python3
"""Synthetic Dagu publication step, with a one-time injected process exit."""
import json
import os
from pathlib import Path
from ledger import InjectedCrash, Ledger

root = Path(os.environ['POC_STATE_DIR'])
store = Ledger(root)
marker = root / 'fault-injected'
try:
    fault = None
    if not marker.exists():
        marker.write_text('exit after index publication\n')
        fault = 'index'
    try:
        snapshot = store.publish('controller', 1, 'operation-1', 'GENESIS', {'answer': 'synthetic'}, crash=fault)
    except InjectedCrash:
        store.close()
        os._exit(75)
    with open(os.environ['DAGU_OUTPUT_FILE'], 'a') as output:
        output.write('snapshot=' + snapshot + '\n')
    print(json.dumps({'snapshot': snapshot, 'status': 'receipt_committed'}))
finally:
    store.close()

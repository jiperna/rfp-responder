#!/usr/bin/env python3
"""Bind the synthetic envelope to Dagu's actual root, child and attempt IDs."""
import json
import os
from pathlib import Path
from wire import atomic_json, validate_request

root = os.environ['ROOT_RUN']
child = os.environ['DAG_RUN_ID']
attempt = os.environ['ATTEMPT_ID']
request = json.loads((Path(__file__).parent / 'wire-request.json').read_text())
request.update(dagu_run_id=root, child_run_id=child, attempt_id=attempt,
               idempotency_key='OP-3.1:' + child + ':' + attempt)
validate_request(request)
atomic_json(Path(os.environ['REQUEST']), request)

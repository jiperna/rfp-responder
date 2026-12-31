#!/usr/bin/env python3
"""One synthetic context operation per invocation; Dagu dispatches all steps."""
import json
import os
import sys
from pathlib import Path
import context_model as model
from wire import atomic_json

HERE = Path(__file__).resolve().parent
path = Path(os.environ['POC_STATE_DIR']) / 'context.json'
state = json.loads(path.read_text()) if path.exists() else {'fragments': [], 'trace': []}
operation = sys.argv[1]
fixture = json.loads((HERE / 'fixtures/context/fragments.json').read_text())
if operation == 'primary':
    if state['fragments']:
        raise ValueError('primary already ingested')
    state['fragments'].append(fixture[0])
elif operation == 'supporting':
    if len(state['fragments']) != 1:
        raise ValueError('primary must be first')
    state['fragments'].extend(fixture[1:])
    model.ingest(state['fragments'])
elif operation == 'synthesize':
    selection = model.select(state['fragments'], 'SECTION', [], ['migration', 'integration'], 9)
    by_id = {fragment['id']: fragment for fragment in state['fragments']}
    state['baseline_manifest'] = selection
    state['baseline_evidence'] = [by_id[ref['id']] for ref in selection['fragments']]
    state['candidate'] = model.baseline_candidate(state['baseline_evidence'])
elif operation == 'adversarial-check':
    state['check'] = model.checked(state['candidate'], state['baseline_evidence'])
elif operation == 'synthetic-review':
    state['decision'] = 'synthetic_approve'
elif operation == 'publish':
    state['baseline'] = model.publish(state['candidate'], state['check'], state['decision'])
elif operation in {'Q1', 'Q2'}:
    if model.member_route(state.get('baseline'), state['baseline_evidence']) != 'baseline_reuse':
        raise ValueError('baseline required')
    required = ['F-ANNEX'] if operation == 'Q1' else []
    manifest = model.select(state['fragments'], operation, required, [], 12)
    manifest['baseline_ref'] = {'id': state['baseline']['id'], 'revision': state['baseline']['revision']}
    state.setdefault('manifests', []).append(manifest)
else:
    raise ValueError('unknown operation')
state['trace'].append({'operation': operation, 'dagu_run_id': os.environ.get('DAG_RUN_ID', 'unknown')})
atomic_json(path, state)

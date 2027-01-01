#!/usr/bin/env python3
"""One synthetic commercial operation per Dagu step."""
import json
import os
import sys
from pathlib import Path
import commercial_model as model
from wire import atomic_json

root = Path(os.environ['POC_STATE_DIR'])
path = root / 'commercial.json'
op = sys.argv[1]
state = json.loads(path.read_text()) if path.exists() else {}
if op == 'initialize':
    if state:
        raise ValueError('already initialized')
    state = {'trace': [], 'phase': 1, 'packages': [
        {'id': 'WP-INTEGRATION', 'revision': 1, 'approval': 'synthetic_approved', 'sections': ['A', 'C'], 'role_days': {'engineer': '12'}},
        {'id': 'WP-RELEASE', 'revision': 1, 'approval': 'synthetic_approved', 'sections': ['B', 'C'], 'role_days': {'engineer': '3'}}],
        'bounds': [{'bounded': False, 'client_accepted': False, 'reviewed': True}],
        'narrative': {'state': 'blocked', 'scenario_revision': None}, 'scenarios': []}
elif op == 'calculate':
    scenario = model.calculate(state['packages'], {'engineer': '1000'}, state['bounds'])
    scenario['revision'] = len(state['scenarios']) + 1
    scenario['source_generation'] = state['phase']
    state['candidate'] = scenario
elif op == 'publish':
    candidate = state.pop('candidate')
    if candidate['revision'] != len(state['scenarios']) + 1 or candidate['source_generation'] != state['phase']:
        raise ValueError('stale scenario')
    state['scenarios'].append(candidate)
elif op == 'activate':
    if not state['scenarios'] or state['scenarios'][-1]['source_generation'] != state['phase']:
        raise ValueError('current scenario required')
    state['narrative'] = {'state': 'conditional_draft', 'scenario_revision': state['scenarios'][-1]['revision']}
elif op == 'amend':
    worklist = json.loads((root / 'state.json').read_text())
    c = next(scope for scope in worklist['scopes'] if scope['id'] == 'C')
    if c['reviewed'] != c['generation']:
        raise ValueError('scope not drained')
    state['before_reentry_trace_length'] = len(worklist['trace'])
    c['generation'] += 1
    atomic_json(root / 'state.json', worklist)
    state['phase'] = 2
    state['packages'][0]['role_days']['engineer'] = '15'
    state['packages'][0]['revision'] = 2
    state['narrative'] = {'state': 'blocked', 'scenario_revision': None}
    state['amendment'] = {'id': 'CHANGE-C', 'scope': 'C', 'actor': 'synthetic_operator'}
elif op == 'controls':
    state['no_bid'] = model.no_bid('human', 'synthetic unbounded exposure')
    state['accepted_boundary_control'] = model.calculate(state['packages'], {'engineer': '1000'}, [{'bounded': True, 'client_accepted': True, 'reviewed': True}])
else:
    raise ValueError('unknown operation')
state['trace'].append({'operation': op, 'phase': state['phase'], 'dagu_run_id': os.environ.get('DAG_RUN_ID', 'unknown'), 'narrative': dict(state['narrative'])})
atomic_json(path, state)

#!/usr/bin/env python3
"""Bounded synthetic operations for the Dagu orchestration experiment.

Dagu owns both loops. This is a single-operator fixture, not a production store.
"""
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(os.environ['POC_STATE_DIR'])
STATE = ROOT / 'state.json'
ROUTES = {'process_scope', 'calculate_scenario', 'activate_scope', 'assess_commitment',
          'owner_decision', 'blocked', 'empty', 'terminal'}


def write_json(path, data):
    fd, temp = tempfile.mkstemp(dir=path.parent, prefix='.tmp-')
    try:
        with os.fdopen(fd, 'w') as stream:
            json.dump(data, stream, indent=2, sort_keys=True)
            stream.write('\n')
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def emit(**values):
    with open(os.environ['DAGU_OUTPUT_FILE'], 'a') as out:
        for key, value in values.items():
            out.write(f'{key}={value}\n')


def main():
    operation = sys.argv[1]
    if operation not in {'query-controller', 'member'}:
        raise ValueError('unknown operation')
    state = json.loads(STATE.read_text())
    run = os.environ.get('DAG_RUN_ID', 'unknown')
    if operation == 'query-controller':
        pending = [s for s in state['scopes'] if s['reviewed'] < s['generation']]
        ready = [s for s in pending if not s.get('blocked', False)]
        if state.get('terminal', False):
            route, scope = 'terminal', 'none'
        elif ready:
            route, scope = 'process_scope', ready[0]['id']
        elif pending:
            route, scope = 'blocked', 'none'
        else:
            route, scope = 'empty', 'none'
        if route not in ROUTES:
            raise ValueError('unknown route')
        state['trace'].append({'operation': operation, 'run': run, 'route': route, 'scope': scope})
        write_json(STATE, state)
        emit(route=route, scope=scope, done=str(route != 'process_scope').lower())
    else:
        scope = next(s for s in state['scopes'] if s['id'] == os.environ['POC_SCOPE'])
        generation = scope['generation']
        pending = [m for m in scope['members'] if m['reviewed'] < generation]
        if pending:
            member = pending[0]
            member['reviewed'] = generation
            state['trace'].append({'operation': operation, 'run': run, 'scope': scope['id'],
                                   'member': member['id'], 'generation': generation})
            # A later scope reopens an earlier scope, including a member already in the FIFO.
            if scope['id'] == 'B' and member['id'] == 'B1' and not state['change_applied']:
                state['scopes'][0]['generation'] += 1
                pending_scope = next((s for s in state['scopes'] if s['id'] == 'C'), None)
                if pending_scope is not None:
                    pending_scope['generation'] += 1
                state['change_applied'] = True
            done = False
        else:
            scope['reviewed'] = generation
            state['trace'].append({'operation': 'ack', 'run': run, 'scope': scope['id'],
                                   'generation': generation})
            done = True
        write_json(STATE, state)
        emit(done=str(done).lower())


if __name__ == '__main__':
    main()

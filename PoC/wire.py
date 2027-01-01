#!/usr/bin/env python3
"""One bounded, synthetic operation and an independent output guard."""
import json
import os
import re
import sys
import tempfile
from pathlib import Path

IDENT = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}$')
ROUTES = {'process_scope', 'calculate_scenario', 'activate_scope', 'assess_commitment', 'owner_decision', 'blocked', 'empty', 'terminal'}
FIELDS = {'schema_version', 'operation_id', 'rfp_id', 'execution_id', 'dagu_run_id', 'child_run_id', 'attempt_id', 'controller_epoch', 'idempotency_key', 'snapshot_id', 'scope_id', 'pass_id', 'input_generation', 'target_refs', 'mode'}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def validate_request(req):
    require(isinstance(req, dict) and set(req) == FIELDS, 'request fields')
    require(type(req['schema_version']) is int and req['schema_version'] == 1, 'schema version')
    require(req['operation_id'] == 'OP-3.1', 'operation is not allowlisted')
    for key in FIELDS - {'schema_version', 'controller_epoch', 'input_generation', 'target_refs', 'mode'}:
        require(isinstance(req[key], str) and IDENT.fullmatch(req[key]) is not None, f'invalid {key}')
    for key in ('controller_epoch', 'input_generation'):
        require(type(req[key]) is int and req[key] > 0, f'invalid {key}')
    require(req['mode'] in {'initial', 'reentry'}, 'invalid mode')
    require(isinstance(req['target_refs'], list) and bool(req['target_refs']), 'missing target refs')
    for ref in req['target_refs']:
        require(isinstance(ref, dict) and set(ref) == {'id', 'revision'}, 'invalid reference')
        require(isinstance(ref['id'], str) and IDENT.fullmatch(ref['id']) is not None, 'invalid ref id')
        require(type(ref['revision']) is int and ref['revision'] > 0, 'invalid ref revision')


def atomic_json(path, obj):
    fd, temp = tempfile.mkstemp(dir=path.parent, prefix='.wire-')
    try:
        with os.fdopen(fd, 'w') as stream:
            json.dump(obj, stream, sort_keys=True, indent=2)
            stream.write('\n')
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def main():
    command, request_path, result_path = sys.argv[1:]
    req = json.loads(Path(request_path).read_text())
    validate_request(req)
    path = Path(result_path)
    if command == 'invoke':
        result = {'schema_version': 1, 'operation_id': req['operation_id'], 'execution_id': req['execution_id'],
                  'status': 'success', 'input_snapshot': req['snapshot_id'], 'control': {'next_action': 'process_scope'},
                  'outputs': {'artifact_ref': 'ART-1'}, 'findings': [], 'approval_refs': []}
        atomic_json(path, result)
    elif command == 'guard':
        result = json.loads(path.read_text())
        require(set(result) == {'schema_version', 'operation_id', 'execution_id', 'status', 'input_snapshot', 'control', 'outputs', 'findings', 'approval_refs'}, 'result fields')
        require(type(result['schema_version']) is int and result['schema_version'] == 1, 'result schema')
        require(result['operation_id'] == req['operation_id'] and result['execution_id'] == req['execution_id'] and result['input_snapshot'] == req['snapshot_id'], 'result identity')
        require(result['status'] == 'success' and set(result['control']) == {'next_action'} and result['control']['next_action'] in ROUTES, 'invalid route or status')
        require(set(result['outputs']) == {'artifact_ref'} and isinstance(result['outputs']['artifact_ref'], str) and IDENT.fullmatch(result['outputs']['artifact_ref']) is not None, 'invalid output ref')
        require(isinstance(result['findings'], list) and isinstance(result['approval_refs'], list), 'invalid lists')
        with open(os.environ['DAGU_OUTPUT_FILE'], 'a') as out:
            out.write('route=' + result['control']['next_action'] + '\n')
            out.write('artifact_ref=' + result['outputs']['artifact_ref'] + '\n')
    else:
        raise ValueError('unknown operation')


if __name__ == '__main__':
    main()

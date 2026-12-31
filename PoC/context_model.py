"""Synthetic context-selection and baseline contracts for the Phase 0 probe."""
import hashlib
import json


class ContextError(Exception):
    pass


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def ingest(fragments):
    if not fragments or fragments[0]['kind'] != 'primary' or any(f['kind'] == 'primary' for f in fragments[1:]):
        raise ContextError('primary RFP must be ingested first and exactly once')
    ids = set()
    for fragment in fragments:
        if set(fragment) != {'id', 'kind', 'anchor', 'tags', 'tokens'} or fragment['id'] in ids:
            raise ContextError('invalid fragment')
        if fragment['kind'] not in {'primary', 'supporting'} or not fragment['anchor'] or type(fragment['tokens']) is not int or fragment['tokens'] <= 0 or not isinstance(fragment['tags'], list):
            raise ContextError('invalid fragment')
        ids.add(fragment['id'])
    return fragments


def select(fragments, member, required_ids, tags, budget):
    by_id = {f['id']: f for f in fragments}
    if set(required_ids) - by_id.keys():
        raise ContextError('required exact link missing')
    selected = [by_id[fragment_id] for fragment_id in dict.fromkeys(required_ids)]
    selected_ids = {f['id'] for f in selected}
    selected.extend(f for f in fragments if f['id'] not in selected_ids and (f['kind'] == 'primary' or set(tags).intersection(f['tags'])))
    if sum(f['tokens'] for f in selected) > budget:
        raise ContextError('mandatory context exceeds budget')
    return {'member': member, 'fragments': [{'id': f['id'], 'anchor': f['anchor']} for f in selected],
            'unclassified': [f['id'] for f in selected if not f['tags']], 'retained_unclassified': [f['id'] for f in fragments if not f['tags']], 'required': list(required_ids)}


def baseline_candidate(fragments):
    return {'id': 'BC-MIG', 'revision': 1, 'source_fingerprint': fingerprint(fragments), 'state': 'candidate'}


def checked(candidate, evidence):
    return {'candidate': fingerprint(candidate), 'evidence': fingerprint(evidence), 'verdict': 'pass'}


def publish(candidate, check, decision):
    if check.get('candidate') != fingerprint(candidate) or check.get('evidence') != candidate.get('source_fingerprint') or check.get('verdict') != 'pass' or decision != 'synthetic_approve':
        raise ContextError('baseline check or decision invalid')
    return dict(candidate, state='reviewed', check=check)


def member_route(baseline, fragments):
    if not baseline or baseline.get('state') != 'reviewed' or baseline.get('source_fingerprint') != fingerprint(fragments):
        return 'baseline_required'
    return 'baseline_reuse'


def check_cache_hit(check, candidate, evidence):
    return check == checked(candidate, evidence)

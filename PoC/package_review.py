#!/usr/bin/env python3
"""Render and validate a synthetic multi-aspect review bundle; no authority or publication."""
import argparse
import json
from pathlib import Path
from wire import atomic_json


class BundleError(Exception):
    pass


def inspect(package, bundle):
    for key in ('candidate_ref', 'base', 'manifest'):
        if not package.get(key) or package.get(key) != bundle.get(key):
            raise BundleError('stale candidate, base or manifest')
    if not package.get('source') or not package.get('coverage') or not package.get('compliance') or 'evidence' not in package or 'dependencies' not in package or 'findings' not in package or 'ai_review' not in package:
        raise BundleError('incomplete package')
    components = package.get('components', [])
    if {x.get('kind') for x in components} != {'narrative', 'assumption', 'design', 'wp_estimate'}:
        raise BundleError('incomplete synthetic package')
    by_kind = {item['kind']: item for item in components}
    if not all(by_kind['assumption'].get(key) for key in ('necessity', 'boundary', 'client_treatment')) or not all(by_kind['wp_estimate'].get(key) for key in ('activity', 'deliverable', 'role_days', 'basis')):
        raise BundleError('missing assumption or estimate basis')
    if type(bundle.get('accept_dependent')) is not bool:
        raise BundleError('dependent disposition must be boolean')
    refs = [x.get('ref') for x in components]
    if not all(refs) or len(set(refs)) != len(refs):
        raise BundleError('invalid component references')
    dispositions = {}
    for item in bundle.get('items', []):
        target = item.get('target')
        if target not in refs or target in dispositions or item.get('disposition') not in {'accepted', 'changes_requested', 'rejected', 'pending', 'no_effect'} or not item.get('rationale'):
            raise BundleError('invalid or stale disposition')
        dispositions[target] = item['disposition']
    for field in ('finding', 'staged_edit'):
        item = bundle.get(field)
        if item and (item.get('target') not in refs or not item.get('text')):
            raise BundleError('stale or invalid draft item')
    complete = all(dispositions.get(ref) in {'accepted', 'no_effect'} for ref in refs)
    if bundle.get('accept_dependent') is True and not complete:
        raise BundleError('dependent acceptance requires complete compatible review')
    return {'candidate_ref': package['candidate_ref'], 'base': package['base'], 'manifest': package['manifest'],
            'component_dispositions': {ref: dispositions.get(ref, 'pending') for ref in refs},
            'complete_review': complete, 'dependent_accepted': bool(bundle.get('accept_dependent')) and complete,
            'finding': bundle.get('finding'), 'staged_edit': bundle.get('staged_edit'),
            'authority': 'synthetic_only_no_business_approval'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action', choices=['show', 'submit'])
    p.add_argument('--package', type=Path, required=True)
    p.add_argument('--bundle', type=Path)
    p.add_argument('--output', type=Path)
    args = p.parse_args()
    package = json.loads(args.package.read_text())
    if args.action == 'show':
        print(json.dumps(package, indent=2))
        return
    if not args.bundle or not args.output:
        p.error('submit requires --bundle and --output')
    result = inspect(package, json.loads(args.bundle.read_text()))
    atomic_json(args.output, result)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()

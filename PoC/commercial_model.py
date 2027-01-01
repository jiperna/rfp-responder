"""Small synthetic calculations for Phase 0 commercial evidence, not underwriting."""
from decimal import Decimal, InvalidOperation


class ScenarioError(Exception):
    pass


def calculate(work_packages, rates, bounds):
    seen = set()
    wp_refs = []
    effort = {}
    links = {}
    for wp in work_packages:
        wp_id = wp['id']
        if wp_id in seen:
            raise ScenarioError('duplicate canonical work package')
        seen.add(wp_id)
        if type(wp.get('revision')) is not int or wp['revision'] < 1:
            raise ScenarioError('invalid work package revision')
        wp_refs.append(f"{wp_id}@{wp['revision']}")
        if wp.get('approval') != 'synthetic_approved':
            raise ScenarioError('estimate is not reviewed')
        links[wp_id] = sorted(set(wp['sections']))
        for role, value in wp['role_days'].items():
            try:
                days = Decimal(str(value))
            except InvalidOperation as exc:
                raise ScenarioError('invalid effort') from exc
            if not days.is_finite() or days < 0 or role not in rates:
                raise ScenarioError('missing rate or invalid effort')
            effort[role] = effort.get(role, Decimal(0)) + days
    parsed_rates = {}
    for role in effort:
        try:
            rate = Decimal(str(rates[role]))
        except InvalidOperation as exc:
            raise ScenarioError('invalid rate') from exc
        if not rate.is_finite() or rate < 0:
            raise ScenarioError('invalid rate')
        parsed_rates[role] = rate
    cost = sum((days * parsed_rates[role] for role, days in effort.items()), Decimal(0))
    bounded = bool(bounds) and all(b.get('bounded') is True and b.get('client_accepted') is True and b.get('reviewed') is True for b in bounds)
    return {'wp_ids': sorted(seen), 'wp_refs': sorted(wp_refs), 'links': links,
            'role_days': {role: str(value) for role, value in sorted(effort.items())},
            'cost': str(cost), 'eligibility': 'qualified_candidate' if bounded else 'conditional_only',
            'unconditional_offer': False}


def affected(changed_refs, dependencies):
    changed = set(changed_refs)
    return sorted(item for item, refs in dependencies.items() if changed.intersection(refs))


def no_bid(actor_kind, reason):
    if actor_kind != 'human' or not reason.strip():
        raise ScenarioError('human decision and rationale required')
    return {'decision': 'no_bid', 'reason': reason}

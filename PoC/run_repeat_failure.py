#!/usr/bin/env python3
"""Compare Dagu repeat behavior after a failed child and a candidate guard."""
import argparse
import json
import os
import shutil
import subprocess
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dagu', default='dagu')
    p.add_argument('--runs-dir', type=Path, default=HERE / '.runs')
    args = p.parse_args()
    version = subprocess.run([args.dagu, 'version'], check=True, capture_output=True, text=True).stdout.strip()
    if version != '2.32.1':
        p.error('requires Dagu 2.32.1')
    root = (args.runs_dir / ('repeat-failure-' + uuid.uuid4().hex)).resolve()
    root.mkdir(parents=True)
    env = dict(os.environ, DAGU_HOME=str(root / 'home'), DAGU_SKIP_EXAMPLES='true')
    outcomes = {}
    def run(case, dag, state, extra=()):
        cmd = [args.dagu, 'start', '--recursive-output', '--run-id', case, str(dag), '--', f'state_dir={state}', *extra]
        proc = subprocess.run(cmd, env=env, text=True, capture_output=True, timeout=60)
        (root / (case + '.stdout.log')).write_text(proc.stdout)
        (root / (case + '.stderr.log')).write_text(proc.stderr)
        return {'command': cmd, 'exit': proc.returncode, 'continued': (state / 'continued').exists(),
                'child_failed': 'status=failed' in proc.stderr, 'child_repeated': 'Repeating step' in proc.stderr}
    for case, dag in [('unguarded', 'poc-repeat-failure.yaml'), ('guarded', 'poc-repeat-guard.yaml'), ('missing', 'poc-repeat-missing.yaml'), ('invalid', 'poc-repeat-invalid.yaml')]:
        state = root / case
        state.mkdir()
        outcomes[case] = run(case, HERE / 'dags' / dag, state)
    missing_calls = (root / 'missing' / 'calls').read_text().splitlines() if (root / 'missing' / 'calls').exists() else []
    invalid_calls = (root / 'invalid' / 'calls').read_text().splitlines() if (root / 'invalid' / 'calls').exists() else []
    normal = root / 'normal'
    normal.mkdir()
    shutil.copyfile(HERE / 'fixture.json', normal / 'state.json')
    dag_text = (HERE / 'dags/controller.yaml').read_text()
    for item in ('ITERATION', 'MEMBER'):
        old = '      condition: ${' + item + '.outputValues.done}\n      expected: \'true\''
        new = '      condition: "${' + item + '.status}:${' + item + '.outputValues.done}"\n      expected: "re:^(failed|aborted|rejected|partially_succeeded):.*$|^succeeded:true$"'
        if old not in dag_text:
            raise RuntimeError('controller repeat form changed; update the probe deliberately')
        dag_text = dag_text.replace(old, new)
    guarded_controller = root / 'guarded-controller.yaml'
    guarded_controller.write_text(dag_text)
    outcomes['normal'] = run('normal', guarded_controller, normal, (f'poc_dir={HERE}',))
    data = json.loads((normal / 'state.json').read_text())
    queries = [(e['route'], e['scope']) for e in data['trace'] if e['operation'] == 'query-controller']
    outcomes['normal']['queries'] = queries
    checks = {
        'original_masks_failure': outcomes['unguarded']['exit'] == 0 and outcomes['unguarded']['child_failed'] and outcomes['unguarded']['child_repeated'] and outcomes['unguarded']['continued'],
        'candidate_stops_on_failure': outcomes['guarded']['exit'] != 0 and outcomes['guarded']['child_failed'] and not outcomes['guarded']['child_repeated'] and not outcomes['guarded']['continued'],
        'candidate_stops_on_missing_output': outcomes['missing']['exit'] != 0 and not outcomes['missing']['continued'] and missing_calls == ['attempt'],
        'invalid_output_repeats_until_limit': outcomes['invalid']['exit'] != 0 and not outcomes['invalid']['continued'] and invalid_calls == ['attempt', 'attempt', 'attempt'],
        'candidate_allows_normal_nested_loop': outcomes['normal']['exit'] == 0 and queries == [('process_scope', 'A'), ('process_scope', 'B'), ('process_scope', 'A'), ('process_scope', 'C'), ('empty', 'none')],
    }
    report = {'probe': 'repeat-child-failure', 'dagu_version': version, 'checks': checks, 'outcomes': outcomes,
              'verdict': 'PASS' if all(checks.values()) else 'FAIL',
              'finding': 'The current repeat condition masks a failed child; the candidate stops that failure but repeats an invalid completion value until the limit.',
              'limitations': ['Candidate not applied to the controller.', 'Other child statuses, retry/resume and concurrent effects remain untested.']}
    (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
    print('Evidence:', root)
    return 0 if all(checks.values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())

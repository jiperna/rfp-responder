#!/usr/bin/env python3
"""Assert Dagu routes each readiness enum once and rejects unknown values."""
import argparse
import json
import os
import subprocess
import uuid
from pathlib import Path
EXPECTED_ROUTES = ('process_scope', 'calculate_scenario', 'activate_scope', 'assess_commitment', 'owner_decision', 'blocked', 'empty', 'terminal')

HERE = Path(__file__).resolve().parent


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--dagu', default='dagu')
    p.add_argument('--runs-dir', type=Path, default=HERE / '.runs')
    args = p.parse_args()
    version = subprocess.run([args.dagu, 'version'], check=True, capture_output=True, text=True).stdout.strip()
    if version != '2.32.1':
        p.error('requires Dagu 2.32.1')
    root = (args.runs_dir / ('routes-' + uuid.uuid4().hex)).resolve()
    root.mkdir(parents=True)
    env = dict(os.environ, DAGU_HOME=str(root / 'home'), DAGU_SKIP_EXAMPLES='true')
    outcomes = {}
    for route in (*EXPECTED_ROUTES, 'unknown'):
        marker = root / (route + '.marker')
        cmd = [args.dagu, 'start', '--run-id', route, str(HERE / 'dags/poc-routes.yaml'), '--', f'poc_dir={HERE}', f'route={route}', f'marker={marker}']
        proc = subprocess.run(cmd, env=env, text=True, capture_output=True)
        (root / (route + '.stdout.log')).write_text(proc.stdout)
        (root / (route + '.stderr.log')).write_text(proc.stderr)
        actual = marker.read_text().splitlines() if marker.exists() else []
        passed = proc.returncode == 0 and actual == [route] if route in EXPECTED_ROUTES else proc.returncode != 0 and not actual
        outcomes[route] = {'command': cmd, 'exit': proc.returncode, 'markers': actual, 'passed': passed}
    report = {'probe': 'readiness-routing', 'dagu_version': version, 'outcomes': outcomes,
              'verdict': 'PASS' if all(x['passed'] for x in outcomes.values()) else 'FAIL',
              'scope': 'partial POC-03: branch dispatch only; handlers are markers, not business operations'}
    (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
    print('Evidence:', root)
    return 0 if report['verdict'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())

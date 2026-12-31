#!/usr/bin/env python3
"""Check whether Dagu agent.run permits the Codex subscription login."""
import argparse
import json
import os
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
    root = (args.runs_dir / ('agent-mode-' + uuid.uuid4().hex)).resolve()
    root.mkdir(parents=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith('OPENAI_') and k != 'CODEX_API_KEY'}
    env.update(DAGU_HOME=str(root / 'home'), DAGU_SKIP_EXAMPLES='true')
    cmd = [args.dagu, 'start', '--run-id', 'agent-login', str(HERE / 'dags/poc-agent-run-login.yaml')]
    proc = subprocess.run(cmd, env=env, text=True, capture_output=True, timeout=30)
    (root / 'runtime.stdout.log').write_text(proc.stdout)
    (root / 'runtime.stderr.log').write_text(proc.stderr)
    expected_failure = proc.returncode != 0 and 'connection_required' in proc.stderr
    report = {'probe': 'agent-run-subscription', 'dagu_version': version, 'command': cmd,
              'expected_failure_observed': expected_failure, 'exit_code': proc.returncode,
              'verdict': 'PASS' if expected_failure else 'FAIL',
              'finding': 'Dagu agent.run rejected a Codex step without a model connection; it did not test a subscription call.',
              'scope': 'negative capability probe, not a POC-11 security pass'}
    (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
    print('Evidence:', root)
    return 0 if expected_failure else 1


if __name__ == '__main__':
    raise SystemExit(main())

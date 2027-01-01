#!/usr/bin/env python3
"""Probe synthetic host-file and network isolation in Dagu's sandbox."""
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
    p.add_argument('--dagu-home', type=Path, help='optional dedicated test home for cached sandbox image')
    args = p.parse_args()
    version = subprocess.run([args.dagu, 'version'], check=True, capture_output=True, text=True).stdout.strip()
    if version != '2.32.1':
        p.error('requires Dagu 2.32.1 and matching sandbox components')
    root = (args.runs_dir / ('sandbox-' + uuid.uuid4().hex)).resolve()
    workspace = root / 'workspace'
    workspace.mkdir(parents=True)
    sentinel = root / 'host-only.txt'
    sentinel.write_text('synthetic host-only sentinel\n')
    home = args.dagu_home.resolve() if args.dagu_home else root / 'home'
    env = dict(os.environ, DAGU_HOME=str(home), DAGU_SKIP_EXAMPLES='true')
    cmd = [args.dagu, 'start', '--recursive-output', '--run-id', 'sandbox-' + uuid.uuid4().hex, str(HERE / 'dags/poc-sandbox.yaml'), '--', f'workspace={workspace}', f'sentinel={sentinel}']
    proc = subprocess.run(cmd, env=env, text=True, capture_output=True, timeout=300)
    (root / 'runtime.stdout.log').write_text(proc.stdout)
    (root / 'runtime.stderr.log').write_text(proc.stderr)
    checks = {'dagu_succeeded': proc.returncode == 0,
              'host_sentinel_unchanged': sentinel.read_text() == 'synthetic host-only sentinel\n',
              'sandbox_reported_denials': 'host sentinel absent; external connection refused' in proc.stdout,
              'dagu_reports_network_policy': 'sandbox refused a connection' in proc.stdout and 'does not list it' in proc.stdout,
              'workspace_mounted': (workspace / 'sandbox-write.txt').read_text() == 'workspace access works' if (workspace / 'sandbox-write.txt').exists() else False}
    report = {'probe': 'sandbox-boundary', 'dagu_version': version, 'command': cmd, 'checks': checks,
              'image': 'node:26@sha256:8a34798af6f10c870a6275d389d816a2db2a940dd3287fe97b2b7e26554561b6',
              'verdict': 'PASS' if all(checks.values()) else 'FAIL',
              'scope': 'partial POC-11: synthetic process and sentinel only; not Codex login, role permissions, host compromise or complete security assurance'}
    (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
    print('Evidence:', root)
    return 0 if all(checks.values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())

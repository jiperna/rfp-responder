#!/usr/bin/env python3
"""Run one synthetic Codex task via Dagu's native harness; consumes allowance."""
import argparse
import json
import os
import re
import shutil
import subprocess
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dagu', default='dagu')
    p.add_argument('--codex', default='codex')
    p.add_argument('--runs-dir', type=Path, default=HERE / '.runs')
    args = p.parse_args()
    dagu_version = subprocess.run([args.dagu, 'version'], check=True, capture_output=True, text=True).stdout.strip()
    codex_version = subprocess.run([args.codex, '--version'], check=True, capture_output=True, text=True).stdout.strip()
    if dagu_version != '2.32.1' or codex_version != 'codex-cli 0.164.0-alpha.11.1':
        p.error('requires pinned Dagu 2.32.1 and Codex CLI 0.164.0-alpha.11.1')
    login = subprocess.run([args.codex, 'login', 'status'], capture_output=True, text=True)
    if login.returncode or 'Logged in using ChatGPT' not in login.stdout + login.stderr:
        p.error('requires ChatGPT login; no API-key fallback')
    root = (args.runs_dir / ('codex-harness-' + uuid.uuid4().hex)).resolve()
    workspace = root / 'workspace'
    workspace.mkdir(parents=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith('OPENAI_') and k != 'CODEX_API_KEY'}
    env.update(DAGU_HOME=str(root / 'home'), DAGU_SKIP_EXAMPLES='true')
    codex = str(Path(shutil.which(args.codex) or args.codex).resolve())
    env['PATH'] = str(Path(codex).parent) + os.pathsep + env.get('PATH', '')
    result_path = root / 'result.json'
    cmd = [args.dagu, 'start', '--recursive-output', '--run-id', 'native-harness', str(HERE / 'dags/poc-codex-harness.yaml'), '--', f'workspace={workspace}', f'result={result_path}']
    proc = subprocess.run(cmd, env=env, text=True, capture_output=True, timeout=180)
    (root / 'runtime.stdout.log').write_text(proc.stdout)
    (root / 'runtime.stderr.log').write_text(proc.stderr)
    result = json.loads(result_path.read_text()) if result_path.exists() else {}
    session = re.search(r'session id:\s*(\S+)', proc.stdout)
    checks = {'dagu_succeeded': proc.returncode == 0,
              'structured_result': set(result) == {'task_id', 'requirement', 'unknowns'} and result.get('task_id') == 'TASK-REQUIREMENT' and isinstance(result.get('requirement'), str) and isinstance(result.get('unknowns'), list),
              'observed_requested_model': 'model: gpt-6.1-terra' in proc.stdout,
              'observed_provider_and_sandbox': 'provider: openai' in proc.stdout and 'sandbox: read-only' in proc.stdout,
              'session_reported': bool(session)}
    report = {'probe': 'codex-native-harness', 'dagu_version': dagu_version, 'codex_version': codex_version,
              'command': cmd, 'checks': checks, 'result': result, 'session_id': session.group(1) if session else None,
              'usage': None, 'usage_note': 'native harness reports a human-readable token total in its trace; machine-readable counts not extracted',
              'verdict': 'PASS' if all(checks.values()) else 'FAIL',
              'scope': 'partial Codex alternative to POC-10; host read isolation, authentication boundaries, quota and Claude-specific behavior remain unverified'}
    (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
    print('Evidence:', root)
    return 0 if all(checks.values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())

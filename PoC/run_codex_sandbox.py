#!/usr/bin/env python3
"""Run one synthetic Codex task inside Dagu's separately signed-in sandbox."""
import argparse
import json
import os
import re
import subprocess
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
IMAGE = 'node:26@sha256:8a34798af6f10c870a6275d389d816a2db2a940dd3287fe97b2b7e26554561b6'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dagu', default='dagu')
    p.add_argument('--dagu-home', required=True, type=Path, help='dedicated Dagu test home with sandbox sign-in')
    p.add_argument('--runs-dir', type=Path, default=HERE / '.runs')
    args = p.parse_args()
    version = subprocess.run([args.dagu, 'version'], check=True, capture_output=True, text=True).stdout.strip()
    if version != '2.32.1':
        p.error('requires Dagu 2.32.1')
    root = (args.runs_dir / ('codex-sandbox-' + uuid.uuid4().hex)).resolve()
    workspace = root / 'workspace'
    workspace.mkdir(parents=True)
    result_path = root / 'result.json'
    env = {k: v for k, v in os.environ.items() if not k.startswith('OPENAI_') and k != 'CODEX_API_KEY'}
    env.update(DAGU_HOME=str(args.dagu_home.resolve()), DAGU_SKIP_EXAMPLES='true')
    login = subprocess.run([args.dagu, 'sandbox', 'sign-in'], env=env, capture_output=True, text=True, timeout=30)
    signed_in = bool(re.search(r'^codex\s+yes\s*$', login.stdout, re.MULTILINE))
    if login.returncode or not signed_in:
        p.error('the dedicated Dagu home must have its own Codex sandbox sign-in')
    run_id = 'sandbox-codex-' + uuid.uuid4().hex
    cmd = [args.dagu, 'start', '--recursive-output', '--run-id', run_id,
           str(HERE / 'dags/poc-codex-sandbox.yaml'), '--', f'workspace={workspace}', f'result={result_path}']
    try:
        proc = subprocess.run(cmd, env=env, text=True, capture_output=True, timeout=300)
        stdout, stderr, exit_code, timed_out = proc.stdout, proc.stderr, proc.returncode, False
    except subprocess.TimeoutExpired as error:
        stdout = error.stdout.decode(errors='replace') if isinstance(error.stdout, bytes) else (error.stdout or '')
        stderr = error.stderr.decode(errors='replace') if isinstance(error.stderr, bytes) else (error.stderr or '')
        exit_code, timed_out = None, True
    # Raw logs remain ignored: do not copy credentials, session material or full
    # provider output into the checked-in evidence.
    (root / 'runtime.stdout.log').write_text(stdout)
    (root / 'runtime.stderr.log').write_text(stderr)
    try:
        result = json.loads(result_path.read_text()) if result_path.exists() else {}
    except json.JSONDecodeError:
        result = {}
    trace = stdout + '\n' + stderr
    cli_version = re.search(r'(?:codex-cli|OpenAI Codex)\s+v?(\d+\.\d+\.\d+[^\s]*)', trace, re.I)
    usage_match = re.search(r'tokens used[^\d]{0,80}(\d[\d,]*)', trace, re.I)
    model_match = re.search(r'\bmodel:\s*([\w.:-]+)', trace, re.I)
    sandbox_match = re.search(r'\bsandbox:\s*([\w.-]+)', trace, re.I)
    checks = {'sandbox_sign_in_present': signed_in,
              'dagu_succeeded': exit_code == 0,
              'structured_synthetic_result': set(result) == {'task_id', 'requirement', 'unknowns'} and result.get('task_id') == 'TASK-REQUIREMENT' and isinstance(result.get('requirement'), str) and isinstance(result.get('unknowns'), list) and all(isinstance(x, str) for x in result.get('unknowns', [])),
              'requested_model_observed': bool(model_match and model_match.group(1) == 'gpt-6.1-terra'),
              'read_only_mode_observed': bool(sandbox_match and sandbox_match.group(1) == 'read-only')}
    report = {'probe': 'codex-in-dagu-sandbox', 'dagu_version': version, 'run_id': run_id,
              'codex_version_observed': cli_version.group(1) if cli_version else None,
              'model_requested': 'gpt-6.1-terra', 'model_observed': model_match.group(1) if model_match else None,
              'sandbox_image': IMAGE, 'configured_network_allowlist': ['chatgpt.com', 'auth.openai.com'],
              'configured_codex_sandbox_mode': 'read-only', 'observed_codex_sandbox_mode': sandbox_match.group(1) if sandbox_match else None,
              'dagu_exit_code': exit_code, 'timed_out': timed_out,
              'checks': checks, 'result': result, 'tokens_used': int(usage_match.group(1).replace(',', '')) if usage_match else None,
              'credential_exposure_note': 'Dagu sandbox sign-in help states the sign-in is accessible to agents and other programs of the sandbox while the command runs; this test does not establish credential confidentiality from the agent.',
              'verdict': 'PASS' if all(checks.values()) else 'FAIL',
              'scope': 'One synthetic task using separate Dagu sandbox login; no real data, human authority, role separation, quota exhaustion, host compromise or complete isolation assurance.'}
    (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print('Evidence:', root)
    print(json.dumps(report, indent=2))
    return 0 if all(checks.values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())

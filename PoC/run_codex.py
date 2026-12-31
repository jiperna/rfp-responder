#!/usr/bin/env python3
"""Run two real subscription-backed Codex tasks via Dagu; consumes allowance."""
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
    p.add_argument('--codex', default='codex')
    p.add_argument('--runs-dir', type=Path, default=HERE / '.runs')
    args = p.parse_args()
    dagu_version = subprocess.run([args.dagu, 'version'], check=True, capture_output=True, text=True).stdout.strip()
    codex_version = subprocess.run([args.codex, '--version'], check=True, capture_output=True, text=True).stdout.strip()
    if dagu_version != '2.32.1' or codex_version != 'codex-cli 0.164.0-alpha.11.1':
        p.error(f'requires pinned Dagu 2.32.1 and Codex CLI 0.164.0-alpha.11.1; got {dagu_version}, {codex_version}')
    login = subprocess.run([args.codex, 'login', 'status'], capture_output=True, text=True)
    if login.returncode or 'Logged in using ChatGPT' not in login.stdout + login.stderr:
        p.error('requires ChatGPT login; no API-key fallback')
    root = (args.runs_dir / ('codex-' + uuid.uuid4().hex)).resolve()
    state = root / 'state'
    state.mkdir(parents=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith('OPENAI_') and k != 'CODEX_API_KEY'}
    env.update(DAGU_HOME=str(root / 'home'), DAGU_SKIP_EXAMPLES='true')
    codex = str(Path(shutil.which(args.codex) or args.codex).resolve())
    cmd = [args.dagu, 'start', '--recursive-output', '--run-id', 'codex-probe', str(HERE / 'dags/poc-codex.yaml'), '--', f'poc_dir={HERE}', f'state_dir={state}', f'codex={codex}']
    proc = subprocess.run(cmd, env=env, text=True, capture_output=True, timeout=330)
    (root / 'runtime.stdout.log').write_text(proc.stdout)
    (root / 'runtime.stderr.log').write_text(proc.stderr)
    manifests = []
    results = []
    for task in ('requirement', 'boundary'):
        path = state / task
        manifests.append(json.loads((path / 'manifest.json').read_text()) if (path / 'manifest.json').exists() else {})
        results.append(json.loads((path / 'result.json').read_text()) if (path / 'result.json').exists() else {})
    checks = {'dagu_succeeded': proc.returncode == 0,
              'two_tasks_succeeded': [m.get('status') for m in manifests] == ['success', 'success'],
              'fresh_distinct_threads': all(m.get('thread_id') for m in manifests) and manifests[0].get('thread_id') != manifests[1].get('thread_id'),
              'distinct_prompt_bindings': all(m.get('prompt_sha256') for m in manifests) and manifests[0].get('prompt_sha256') != manifests[1].get('prompt_sha256'),
              'distinct_guidance_bindings': all(m.get('inlined_synthetic_guidance', {}).get('sha256') for m in manifests) and manifests[0]['inlined_synthetic_guidance']['sha256'] != manifests[1]['inlined_synthetic_guidance']['sha256'],
              'correct_task_ids': [r.get('task_id') for r in results] == ['TASK-REQUIREMENT', 'TASK-BOUNDARY'],
              'no_recorded_tools': all(m.get('item_types') == ['agent_message'] for m in manifests)}
    report = {'probe': 'codex-cli-adapter', 'dagu_version': dagu_version, 'codex_version': codex_version,
              'command': cmd, 'checks': checks, 'manifests': manifests, 'results': results,
              'verdict': 'PASS' if all(checks.values()) else 'FAIL',
              'scope': 'partial Codex alternative to POC-10; no proof of Claude behavior, ambient read isolation, actual model identity, quota handling or harness comparison'}
    (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
    print('Evidence:', root)
    return 0 if all(checks.values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())

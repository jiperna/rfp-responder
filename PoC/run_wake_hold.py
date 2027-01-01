#!/usr/bin/env python3
"""Probe a Dagu run holding its own next step and external release."""
import argparse
import json
import os
import shutil
import subprocess
import time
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
    root = (args.runs_dir / ('wake-hold-' + uuid.uuid4().hex)).resolve()
    root.mkdir(parents=True)
    env = dict(os.environ, DAGU_HOME=str(root / 'home'), DAGU_SKIP_EXAMPLES='true')
    dag = HERE / 'dags/poc-wake-hold.yaml'
    subprocess.run([args.dagu, 'validate', str(dag)], env=env, check=True, capture_output=True)
    cases = []
    for mode in ('waiting', 'early'):
        state = root / mode
        state.mkdir()
        cmd = [args.dagu, 'start', '--run-id', mode, str(dag), '--',
               'state_dir=' + str(state), 'dagu=' + str(Path(shutil.which(args.dagu) or args.dagu).resolve())]
        proc = subprocess.Popen(cmd, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            deadline = time.monotonic() + 15
            while time.monotonic() < deadline and not (state / 'held').exists():
                if proc.poll() is not None:
                    raise RuntimeError('run ended before hold: ' + proc.communicate()[1])
                time.sleep(.05)
            if not (state / 'held').exists():
                raise RuntimeError('hold was not set')
            if mode == 'waiting':
                stdout, stderr = proc.communicate(timeout=15)
                run_exit = proc.returncode
            else:
                stdout, stderr, run_exit = None, None, None
            before = subprocess.run([args.dagu, 'status', '--run-id', mode, '-f', 'json', 'poc-wake-hold'],
                                    env=env, text=True, capture_output=True, timeout=15, check=True)
            before_status = json.loads(before.stdout)['status']
            release = subprocess.run([args.dagu, 'release', '--run-id', mode, '--step', 'wake', 'poc-wake-hold'],
                                     env=env, text=True, capture_output=True, timeout=30)
            if mode == 'early':
                stdout, stderr = proc.communicate(timeout=15)
                run_exit = proc.returncode
            after = subprocess.run([args.dagu, 'status', '--run-id', mode, '-f', 'json', 'poc-wake-hold'],
                                   env=env, text=True, capture_output=True, timeout=15, check=True)
            after_status = json.loads(after.stdout)['status']
            lines = (state / 'resumed').read_text().splitlines() if (state / 'resumed').exists() else []
            expected_before = 'waiting' if mode == 'waiting' else 'running'
            checks = {'before_status_expected': before_status == expected_before,
                      'release_succeeded': release.returncode == 0,
                      'same_run_completed': after_status == 'succeeded' and lines == ['resumed'],
                      'initial_start_returned_success': run_exit == 0}
            cases.append({'mode': mode, 'run_id': mode, 'before': before_status, 'after': after_status,
                          'checks': checks, 'release_exit': release.returncode,
                          'initial_stdout': stdout, 'initial_stderr': stderr,
                          'release_stdout': release.stdout, 'release_stderr': release.stderr})
        finally:
            if proc.poll() is None:
                proc.terminate()
                proc.communicate(timeout=10)
    report = {'probe': 'self-hold-and-release', 'dagu_version': version,
              'scope': 'Synthetic local Dagu step hold/release, no actual human approval or application review; not a selected production binding, crash or distributed recovery.',
              'cases': cases}
    (root / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print('Evidence:', root)
    for case in cases:
        print(case['mode'], case['before'], '->', case['after'], case['checks'])
    return 0 if all(all(c['checks'].values()) for c in cases) else 1


if __name__ == '__main__':
    raise SystemExit(main())

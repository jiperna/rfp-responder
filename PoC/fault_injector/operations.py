#!/usr/bin/env python3
"""Inject one member failure, then run the ordinary synthetic operation."""
import os
import runpy
import sys
from pathlib import Path

root = Path(os.environ['POC_STATE_DIR'])
if len(sys.argv) > 1 and sys.argv[1] == 'member' and not (root / 'injected-failure').exists():
    (root / 'injected-failure').write_text('synthetic member failure\n')
    raise SystemExit(42)
runpy.run_path(str(Path(__file__).resolve().parents[1] / 'operations.py'), run_name='__main__')

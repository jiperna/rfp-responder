#!/usr/bin/env python3
"""Validate the finite synthetic controller route before Dagu dispatches it."""
import os
import sys

from route_values import ROUTES
route = os.environ['POC_ROUTE']
if route not in ROUTES:
    print('unknown route', file=sys.stderr)
    raise SystemExit(2)
with open(os.environ['DAGU_OUTPUT_FILE'], 'a') as output:
    output.write('route=' + route + '\n')

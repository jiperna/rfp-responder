#!/usr/bin/env python3
"""Record actual start/end intervals for an isolated Dagu work fixture."""
import json
import os
import sys
import time

path, item, label, outcome = sys.argv[1:]


def emit(event):
    record = (json.dumps({'item': item, 'label': label, 'event': event,
                          'time_ns': time.time_ns()}) + '\n').encode()
    fd = os.open(path, os.O_CREAT | os.O_WRONLY | os.O_APPEND, 0o600)
    try:
        os.write(fd, record)
    finally:
        os.close(fd)


emit('start')
time.sleep(2)
emit('end')
raise SystemExit(1 if outcome == 'fail' else 0)

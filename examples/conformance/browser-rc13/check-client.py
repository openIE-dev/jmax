"""Linux regression cases for the bounded single-project session adapter."""
import os
from pathlib import Path
import sys
import tempfile
from resident import Session

if not __debug__:
    raise ValueError("Run with assertions")
exe = sys.argv[1]
with Session(exe) as worker:
    directory = Path(worker.directory.name)
    for i in range(64):
        assert worker.replace(f'{i}+1')['result']['numeric'] == i+1
    try:
        worker.replace('5')
    except RuntimeError:
        pass
    else:
        raise AssertionError('message limit')
assert not directory.exists()
with Session(exe) as worker:
    assert worker.replace('let sample = 11\nsample')['result']['numeric'] == 11
    worker.worker.kill()
    worker.worker.wait()
    try:
        worker.replace('sample')
    except (RuntimeError, BrokenPipeError):
        pass
    else:
        raise AssertionError('worker death')
    assert worker.worker is None and not worker.remaining
with Session(exe) as worker:
    assert not worker.replace('sample')['ok']
    assert worker.replace('6*7')['result']['numeric'] == 42
print('PASS session retirement, worker death, cleanup and project separation')

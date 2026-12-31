"""Verify calculation and affinity selection without changing the calling process."""
import json, os, subprocess, sys
from pathlib import Path
if not __debug__:
    raise ValueError('enable assertions')
allowed = os.sched_getaffinity(0)
for mask in (allowed, {min(allowed)}):
    child = subprocess.run(['taskset','-c',','.join(map(str,sorted(mask))),sys.executable,
                            Path(__file__).with_name('launch.py'),Path(sys.argv[1]).resolve()],
                            input=b'{"op":"replace","source":"6*7"}\n',capture_output=True,timeout=12,check=True)
    cpu = int(child.stderr.splitlines()[0].split()[-1])
    assert cpu in mask and json.loads(child.stdout)['result']['numeric'] == 42
    assert os.sched_getaffinity(0) == allowed
    print('PASS restricted selection' if len(mask)==1 else 'PASS automatic selection', cpu)

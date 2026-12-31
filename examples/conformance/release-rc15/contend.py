"""Pin one competing job to the same logical CPU for a bounded contention test."""
import os
from pathlib import Path
import subprocess
import sys

source = Path(__file__).resolve().parent
cpu = sys.argv[3]
os.sched_setaffinity(0, {int(cpu)})
# The peer expires even if the driver is terminated. Inherit rb's nice setting.
peer = subprocess.Popen([sys.executable, '-c',
    'import time\nend=time.monotonic()+100\nwhile time.monotonic()<end: pass'])
try:
    subprocess.run([sys.executable,'-B',source/'tail.py',*sys.argv[1:4]],check=True,timeout=88)
    if peer.poll() is not None:
        raise RuntimeError('competing process exited early')
    Path('tail.json').replace('pressure.json')
finally:
    peer.terminate()
    peer.wait()

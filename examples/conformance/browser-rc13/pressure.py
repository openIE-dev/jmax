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
    for driver, name in [('diagnostic', 'cpu'), ('residency', 'resident')]:
        args = sys.argv[1:3] if driver == 'diagnostic' else [sys.argv[2],sys.argv[4]]
        subprocess.run([sys.executable,'-B',source/(driver+'.py'),*args,cpu],check=True,timeout=48)
        if peer.poll() is not None:
            raise RuntimeError('peer exited early')
        Path(('diagnostic' if driver=='diagnostic' else 'resident')+'.json').replace('busy-'+name+cpu+'.json')
finally:
    peer.terminate()
    peer.wait()

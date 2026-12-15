"""Record raw process, session and whole-package metrics on Linux."""
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
import select
from subprocess import Popen, PIPE, check_output
import sys
import time

if not __debug__:
    raise SystemExit("Enable validation")
exe = Path(sys.argv[1]).resolve()
label, cpu = sys.argv[2],int(sys.argv[3])
os.sched_setaffinity(0,{cpu})
assert os.sched_getaffinity(0)=={cpu}
os.environ.update(OMP_NUM_THREADS="1",RAYON_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
zone = Path("/sys/class/powercap/intel-rapl:0")
register = zone/"energy_uj"
limit = int((zone/"max_energy_range_uj").read_text())
assert (zone/"name").read_text().strip().startswith("package") and limit>0
def power_counter():
    n = int(register.read_text())
    assert 0<=n<=limit
    return n

def new_session():
    return Popen([exe,"session","--json"],stdin=PIPE,stdout=PIPE)

def send(p,n):
    request = {"op":"replace","source":f"sum(k for k in 1..={n})"}
    p.stdin.write((json.dumps(request)+"\n").encode())
    p.stdin.flush()
    if not select.select([p.stdout],[],[],30)[0]:
        p.kill()
        raise RuntimeError("No reply within 30 s")
    reply = json.loads(p.stdout.readline())
    assert reply["ok"] and reply["result"]["numeric"]==n*(n+1)//2,reply
    return reply["result"]["numeric"]

high_water = []
def close(p):
    status = Path(f"/proc/{p.pid}/status").read_text().splitlines()
    peak = next(s for s in status if s.startswith("VmHWM:"))
    assert peak.endswith(" kB")
    high_water.append(int(peak.split()[1]))

    p.stdin.close()
    assert p.wait(timeout=10)==0
    p.stdout.close()

info = dict(host=label,utc=datetime.now(timezone.utc).isoformat(),cpu=cpu,
    model=next(line.split(":",1)[1].strip() for line in Path("/proc/cpuinfo").read_text().splitlines() if line.startswith("model name")),
    os=platform.freedesktop_os_release()["PRETTY_NAME"],kernel=platform.release(),arch=platform.machine(),
    python=platform.python_version(),governor=Path(f"/sys/devices/system/cpu/cpu{cpu}/cpufreq/scaling_governor").read_text().strip(),
    sha256=sha256(exe.read_bytes()).hexdigest(),version=check_output([exe,"--version"],text=True).strip(),
    counter=str(register),range_uj=limit,scope="entire CPU package, including other activity")
clock=time.perf_counter_ns
cold = []
for i in range(9):
    start=clock()
    p=new_session()
    send(p,10000+i)
    cold.append(clock()-start)
    close(p)
p=new_session()
assert os.sched_getaffinity(p.pid)=={cpu}
for n in range(9900,9905):
    send(p,n)
batches=[]
for block in range(5):
    samples=[]
    before=power_counter()
    start=clock()
    for i in range(64):
        n=10000+block*64+i
        t=clock()
        total=send(p,n)
        samples.append([n,total,clock()-t])
    dt=clock()-start
    after=power_counter()
    assert 0<(after-before)%limit and 0<dt<30000000000
    batches.append(dict(start_uj=before,end_uj=after,elapsed_ns=dt,requests=samples))
close(p)
rss=max(high_water)
assert rss>0
print(json.dumps(dict(machine=info,cold_ns=cold,warm=batches,hwm_kib=high_water,peak_rss_kib=rss),allow_nan=False,indent=2))

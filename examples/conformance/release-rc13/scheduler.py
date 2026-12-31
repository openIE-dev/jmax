"""Separate first-reply wall, scheduled CPU and queue times. No benchmark exclusions."""
import hashlib,json,math,os,subprocess,sys,time,select
from pathlib import Path
from statistics import median
sys.path.insert(0,str(Path(sys.argv[3]).resolve()))
from workloads import SPEC,source,expected,edits
if not __debug__: raise ValueError("enable assertions")
files=[Path(x).resolve() for x in sys.argv[1:3]]
cpu=SPEC["cpu"]
os.sched_setaffinity(0,{cpu})
os.environ["RAYON_NUM_THREADS"]="1"
def times(pid):
    return list(map(int,Path(f'/proc/{pid}/schedstat').read_text().split()[:2]))
def run(n,j):
    task="harvest"
    item=next(iter(edits(n%SPEC['rounds'])))
    msg=source("candidate",task,item)
    before=times('self')
    start=time.monotonic_ns()
    with subprocess.Popen([files[j],"session","--json"],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as p:
        try:
            p.stdin.write(msg)
            p.stdin.flush()
            if not select.select([p.stdout],[],[],20)[0]:raise TimeoutError()
            line=p.stdout.readline()
            elapsed=time.monotonic_ns()-start
            parent=times('self')
            child=times(p.pid)
            data=json.loads(line)
            assert data["ok"] and not data["result"]["truncated"]
            assert math.isclose(data["result"]["numeric"],expected(task,item),**SPEC["tolerance"])
            p.stdin.close()
            assert p.wait(timeout=10)==0 and not p.stdout.read()
        finally:
            if p.poll() is None:p.kill()
    return dict(engine=j,wall=elapsed,child_cpu=child[0],child_wait=child[1],parent_cpu=parent[0]-before[0],parent_wait=parent[1]-before[1])
rows=[[run(i,j) for j in ((0,1) if i%2==0 else (1,0))] for i in range(80)]
report=dict(binaries=[hashlib.sha256(f.read_bytes()).hexdigest() for f in files],cpu=cpu,pairs=rows,median_ns=[])
for j in (0,1):
    report['median_ns'].append({k:median(r[k] for pair in rows for r in pair if r['engine']==j) for k in rows[0][0] if k!='engine'})
print(json.dumps(report))

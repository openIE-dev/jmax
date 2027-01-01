"""Compare full responses across cache hits, invalidations and an eviction."""
import sys, hashlib, subprocess as sp, json, os
from pathlib import Path

if not __debug__: raise RuntimeError("enable assertions")
old, new = [Path(p).resolve() for p in sys.argv[1:]]
def case(x, n=2048, op='*'):
    return dict(op="replace", source=f"sum(k{x if op=='' else op+str(x)} for k in 1..={n})")
first=case("0.125")
steps=([first]*4+[case("-0.125"),case("0.125",2047),case("0.125",2048,"/"),
       case("0.125",2048,"+"),first,dict(op="fresh"),dict(op="reset"),first,
       case("0.0",2048,"/"),first]+[case(f"{v}.25") for v in range(66)]+[first]*3)
def run(exe,flags,sequence,work=100000000):
    body=b''.join(json.dumps(x).encode()+b'\n' for x in sequence)
    p=sp.run([exe,*flags,'session','--json'],input=body,timeout=30,capture_output=True,
             env=dict(PATH='',RAYON_NUM_THREADS='1',JMAX_WORK_LIMIT=str(work)))
    return p
modes=[[],['--isolate','--'],['--isolate','--stream','--']]
control=run(old,[],steps)
rows=list(map(json.loads,control.stdout.splitlines()))
assert len(rows)==len(steps) and [i for i,r in enumerate(rows) if not r['ok']]==[12]
for exe in (old,new):
    for flags in modes:
        p=run(exe,flags,steps)
        assert p.returncode==0 and p.stdout==control.stdout, (exe,flags,p.stderr[:80])
# One request contains the same sum twice. Its second evaluation should hit
# the history even when the process refuses further input on budget exhaustion.
expr=first['source']
double=[dict(op="replace",source=f"({expr})+({expr})")]
def threshold(exe):
    lo,hi=0,1000000
    while lo+1<hi:
        mid=(lo+hi)//2
        p=run(exe,[],double,mid)
        if p.returncode==0 and json.loads(p.stdout)['ok']: hi=mid
        else:
            assert b'work budget' in (p.stdout+p.stderr).lower(),(p.returncode,p.stdout[:100],p.stderr[:100])
            lo=mid
    assert json.loads(run(exe,[],double,hi).stdout)['ok']
    return hi
limit=threshold(old)
assert threshold(new)==limit
print(json.dumps(dict(frames=len(rows),modes=len(modes),double_work=limit,
                      response_sha256=hashlib.sha256(control.stdout).hexdigest())))

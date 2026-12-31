"""Compare identical cold CLI, notebook and session requests in balanced order."""
from pathlib import Path
import json, sys, os, subprocess, hashlib, itertools, statistics, select, time
from statistics import median
if not __debug__: raise RuntimeError("assertions required")
bins=list(map(Path,sys.argv[1:4]))
book=Path(sys.argv[4])
assert len(bins)==3
if hasattr(os,"sched_setaffinity"):
    os.sched_setaffinity(0,{8})
env=dict(os.environ)
env.pop("RAYON_NUM_THREADS",None)
report={"sha256":[hashlib.sha256(p.read_bytes()).hexdigest() for p in bins],"order":[],"work":{}}
for i,p in enumerate(bins):
    assert subprocess.check_output([p,"--version"]).strip()==f"jmax 0.1.34-rc.{(11,12,13)[i]}".encode()
orders=list(itertools.permutations(range(3)))*7
report["order"]=orders
for name,args in [("eval",["eval","6*7"]),("notebook",["notebook",str(book),"--json","--fresh"]),("session",["session","--json"])]:
    times=[[],[],[]]
    previous=None
    for n,order in enumerate(orders):
        for i in order:
            start=time.perf_counter_ns()
            if name=="session":
                with subprocess.Popen([bins[i],*args],env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE) as p:
                    p.stdin.write(b'{"op":"append","source":"6*7"}\n')
                    p.stdin.flush()
                    assert select.select([p.stdout],[],[],10)[0]
                    result=p.stdout.readline()
                    elapsed=time.perf_counter_ns()-start
                    p.stdin.close()
                    assert p.wait(timeout=15)==0 and json.loads(result)["result"]["numeric"]==42
            else:
                result=subprocess.check_output([bins[i],*args],env=env,timeout=30)
                elapsed=time.perf_counter_ns()-start
                if name=="eval": assert result.strip()==b"I64(42)"
                else: assert result and all(json.loads(line)["ok"] for line in result.splitlines())
            if previous is None: previous=result
            assert previous==result, name
            if n>=6:times[i].append(elapsed)
    med=[median(t) for t in times]
    report["work"][name]=dict(medians_ns=med,samples_ns=times,
        ratios=[median(c/b for c,b in zip(times[2],t)) for t in times[:2]])
    print(name,"milliseconds",*[round(x/1e6,3) for x in med],"rc13/rc12",round(report["work"][name]["ratios"][1],3),flush=True)
Path("startup.json").write_text(json.dumps(report,indent=2)+"\n")

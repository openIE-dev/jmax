"""Two-engine subset of performance v1. Use the existing measures and fixed budgets."""
from pathlib import Path
import os,sys,math,json
from statistics import median
sys.path.insert(0,str(Path(sys.argv[3]).resolve()))
from measure import block, SPEC, COMMANDS, fingerprint
SPEC["cpu"]=int(os.environ.get("JMAX_BENCH_CPU",SPEC["cpu"]))
os.sched_setaffinity(0,{SPEC["cpu"]})
os.environ["RAYON_NUM_THREADS"]="1"
roles=("baseline","candidate")
for key,arg in zip(roles,sys.argv[1:3]):
    COMMANDS[key][0]=str(Path(arg).resolve())
report=dict(executables=[fingerprint(COMMANDS[k][0]) for k in roles],samples=[],ratios={},failures=[])
for task in SPEC["workloads"]:
    blocks={k:[] for k in roles}
    for i in range(SPEC["rounds"]):
        for role in (roles if i%2==0 else roles[::-1]):
            b=block(task,role,i,False)
            report["samples"].append(b)
            warm=sorted(r[2] for r in b["requests"][1+SPEC["warmups"]:])
            blocks[role].append(dict(cold_ns=b["requests"][0][2],warm_ns=median(warm),
                tail_ns=warm[math.ceil(.95*len(warm))-1],peak_kib=b["peak_kib"]))
    ratios={}
    for metric,limit in SPEC["max_ratio"].items():
        ratios[metric]=median(c[metric]/b[metric] for b,c in zip(*[blocks[k] for k in roles]))
        if ratios[metric]>limit:report["failures"].append([task,metric])
    report["ratios"][task]=ratios
    print(task,ratios,flush=True)
Path("interactive.json").write_text(json.dumps(report,allow_nan=False)+"\n")
print("outside budget",report["failures"])
if report["failures"]:raise SystemExit(1)

"""Recompute all metrics from raw samples. A regression fails the entire report."""
import json
import math
from pathlib import Path
import re
import statistics
import sys
from workloads import HERE, SPEC, fingerprint, order, edits, expected, digest_inputs

METRICS = ("cold_ns","warm_ns","tail_ns","peak_kib")
SCRIPTS = {"session.R","session.m","session.jl","run.sh","budget.json","workloads.py","measure.py"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def positive(n):
    return type(n) is int and n > 0


def assess(log):
    machine = log["machine"]
    roles = SPEC["roles"]
    require(machine["cpu"] == SPEC["cpu"] and machine["arch"]=="x86_64", "hardware")
    require(machine["inputs"] == {k:fingerprint(HERE/k) for k in SCRIPTS}, "protocol changed")
    require(set(machine["versions"]) == set(machine["binaries"]) == set(roles), "missing engine")
    for k in roles:
        require(machine["versions"][k] and re.fullmatch("[a-f0-9]{64}",machine["binaries"][k]),k)
    require(machine["binaries"]["baseline"] != machine["binaries"]["candidate"], "same binary")
    require(set(METRICS)==set(SPEC["max_ratio"]), "missing budget")
    tasks = SPEC["workloads"]
    rounds = range(SPEC["rounds"])
    blocks = log["blocks"]
    schedule = [(i,t,k) for i in rounds for t in tasks for k in order(i,t)]
    require(len(blocks)==len(schedule),"incomplete run")
    grouped = {t:{k:[] for k in roles} for t in tasks}
    for b,(i,t,k) in zip(blocks,schedule,strict=True):
        require((b["round"],b["task"],b["role"])==(i,t,k), "run order")
        require(b["inputs"]==digest_inputs(k,t,i), "input changed")
        requests = b["requests"]
        require(positive(b["peak_kib"]) and len(requests)==len(edits(i)),"block length or memory")
        for (edit,result,latency),j in zip(requests,edits(i),strict=True):
            require(type(edit) is int and edit==j and positive(latency), "request identity or timing")
            require(type(result) in (float,int) and math.isclose(result,expected(t,j),**SPEC["tolerance"]),
                    f"wrong answer for {k} {t} {j}")
        warm = sorted(x[2] for x in requests[1+SPEC["warmups"]:])
        grouped[t][k].append(dict(cold_ns=requests[0][2],warm_ns=statistics.median(warm),
                                  tail_ns=warm[math.ceil(.95*len(warm))-1],peak_kib=b["peak_kib"]))
    summary = {}
    failures = []
    for t in tasks:
        medians = {k:{metric:statistics.median(b[metric] for b in grouped[t][k])
                      for metric in METRICS} for k in roles}
        ratios = {}
        for metric in METRICS:
            pairs = [b[metric]/a[metric] for a,b in
                     zip(grouped[t]["baseline"],grouped[t]["candidate"],strict=True)]
            ratios[metric] = statistics.median(pairs)
            if ratios[metric] > SPEC["max_ratio"][metric]:
                failures.append([t,metric])
        summary[t] = {"medians":medians,"paired_ratios":ratios}
    return dict(protocol=SPEC["protocol"],blocks=len(blocks),
                replies=sum(len(b["requests"]) for b in blocks),
                workloads=summary,regressions=failures,passed=not failures)


if __name__=="__main__":
    if len(sys.argv)!=2:
        raise SystemExit("usage: python3 gate.py raw.json")
    result=assess(json.loads(Path(sys.argv[1]).read_text()))
    print(json.dumps(result,indent=2,sort_keys=True,allow_nan=False))
    sys.exit(0 if result["passed"] else 1)

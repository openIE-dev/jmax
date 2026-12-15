#!/usr/bin/env python3
"""Analytic and failure-path replay for the native JMax scalar IVP interface."""
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys

if not __debug__:
    raise RuntimeError("Enable Python assertions")
exe = Path(sys.argv[1]).resolve()
print("JMax SHA256", hashlib.sha256(exe.read_bytes()).hexdigest())

def ode(expr, y0, *args, valid=True):
    proc = subprocess.run([exe,"ode",expr,str(y0),"--json",*map(str,args)],
                          text=True,capture_output=True,timeout=20)
    if not valid:
        assert proc.returncode in (1,2) and not proc.stdout and proc.stderr, proc
        return
    assert proc.returncode == 0, proc.stderr
    answer = json.loads(proc.stdout)
    assert answer["schema"] == "jmax.ode.v1"
    return answer

for method,rate in [("rk45",1),("rosenbrock",1000)]:
    # Fast boundary layer followed by a nearly flat solution.
    rhs = f"-{rate}*y"
    times = sorted({0.0,0.9,1.0, *(i/(20*rate) for i in range(1,20))})
    sample = ",".join(map(str,times))
    for tol in [1e-5,1e-8]:
        run = ode(rhs,1,"--method",method,"--sample",sample,"--rtol",tol,"--atol",tol/1000,
                  "--events","y-0.5")
        assert run["method"] == method and run["rtol"] == tol and run["atol"] == tol/1000
        assert run["final"][0] == 1 and not run["terminated"]
        assert len(run["events"]) == 1 and run["accepted_steps"] > 0
        assert abs(rate*run["events"][0][0]-math.log(2)) < 25*tol
        assert [p[0] for p in run["samples"]] == times
        error=max(abs(y-math.exp(-rate*t)) for t,y in run["samples"])
        assert error < 25*tol, (method,tol,error)
        print(f"PASS {method} rate={rate} rtol={tol} dense={len(times)} max_abs={error:.4g}")
    for start,end,root in [(0,3,0.3),(1,-2,0.7)]:
        run = ode("1",start,"--t0",start,"--tf",end,"--method",method,
                  "--events",f"1e-240*(y*y-{root**2})","--terminal","--h0",0.5,
                  "--sample",(start+root)/2,"--max-steps",1)
        assert run["terminated"] and run["accepted_steps"] == 1
        assert run["events"] == [run["final"]]
        assert all(abs(value-root)<1e-10 for value in run["final"])
        t,y=run["samples"][0]
        assert abs(t-y)<1e-10
        print(f"PASS {method} terminal {start} to {end} at {root}")
    invalid = [
        ["--rtol",-1],["--atol",0],["--h0",0],["--max-steps",1,"--h0",0.001],
        ["--events","missing-1"],["--sample","2"],["--terminal"],
        ["--events","y-0.5","--terminal","--sample","0.9"],["--events","sqrt(-1)"]
    ]
    for args in invalid:
        ode(rhs,1,"--method",method,*args,valid=False)
    print(f"PASS {method} {len(invalid)} invalid requests failed without a result")
ode("1",0,"--method","unknown",valid=False)
ode("1",0,"--stiff","--events","y-1",valid=False)
print("PASS 8 analytic integrations and 20 rejected requests")

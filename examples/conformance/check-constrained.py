#!/usr/bin/env python3
"""Replay KKT and failure checks against closed-form disk projections."""
import hashlib
import json
import math
from pathlib import Path
import random
import subprocess
import sys

if not __debug__:
    raise RuntimeError("Enable Python assertions")
exe=Path(sys.argv[1]).resolve()
print("JMax SHA256",hashlib.sha256(exe.read_bytes()).hexdigest())

def solve(expr,start,cons,status=0):
    result=subprocess.run([exe,"minimize",expr,*map(str,start),"--constraints",cons,"--json"],
                          text=True,capture_output=True,timeout=15)
    assert result.returncode==status, (expr,start,cons,result)
    if status==1:
        assert not result.stdout and result.stderr
        return
    r=json.loads(result.stdout)
    assert r["schema"]=="jmax.constrained.v1"
    assert r["converged"] == (status==0)
    assert r["constraints"]==cons and r["objective"]==expr
    assert len(r["initial"])==len(start)
    assert max(abs(x-y) for x,y in zip(r["initial"],start))<1e-14
    return r

for seed in (13,29,101,502):
    rng=random.Random(seed)
    start=[rng.uniform(-1,1) for i in range(2)]
    for a,b in [(3,4),(0.2,0.3)]:
        expr=f"(x-{a})^2+(y-{b})^2"
        cons="x^2+y^2 <= 1"
        r=solve(expr,start,cons)
        assert r==solve(expr,start,cons)
        assert r["variables"]==["x","y"]
        x,y=r["x"]
        norm=max(1,math.hypot(a,b))
        assert math.dist([x,y],[a/norm,b/norm])<1e-6
        assert abs((norm-1)**2-r["value"])<1e-6
        grad=[2*(x-a),2*(y-b)]
        assert math.dist(r["gradient"],grad)<1e-7
        mu,=r["mu"]
        assert mu>=0 and abs(mu-(norm-1))<1e-5
        g=x*x+y*y-1
        assert abs(g-r["inequality"][0])<1e-12
        assert abs(r["max_violation"]-max(0,g))<1e-12
        assert abs(abs(mu*g)-r["complementarity"])<1e-12
        stationarity=max(abs(grad[0]+2*mu*x),abs(grad[1]+2*mu*y))
        assert abs(r["stationarity"]-stationarity)<1e-7
        for key,bound in [("max_violation",1e-8),("stationarity",1e-5),("complementarity",1e-4)]:
            assert 0<=r[key]<=bound, r
        print(f"PASS seed={seed} target=({a},{b}) residual={r['max_violation']:.3g} stationarity={stationarity:.3g}")
r=solve("x^2+y^2",[1,1],"x+y=2;x>=0")
assert math.dist(r["x"],[1,1])<1e-7 and abs(r["lambda"][0]+2)<1e-6
r=solve("x^2",[0],"x<=0;x>=1",2)
assert r["max_violation"]>=0.5
print("PASS mixed constraints and infeasible bounds with nonzero exit")
for cons in ("x<1","x<=1<=2","sqrt(-1)<=x","x>=1; y<=1"):
    solve("x^2",[0],cons,1)
print("PASS 8 seeded projections with gradients, multiplier checks and exact repeats, 4 invalid requests")

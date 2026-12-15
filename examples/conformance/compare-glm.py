#!/usr/bin/env python3
"""Generalized linear models checked against R's default canonical links."""
from pathlib import Path
import hashlib
import json
import math
import subprocess
import sys
import tempfile

if not __debug__:
    raise RuntimeError("Enable Python assertions")
exe = Path(sys.argv[1]).resolve()
print("JMax SHA256",hashlib.sha256(exe.read_bytes()).hexdigest())
print(subprocess.check_output(["Rscript","--vanilla","-e","cat(R.version.string)"],text=True))
x = list(range(-3,4))*3
off = [math.log(i%3+1) for i in range(len(x))]
ys = {
    "binomial":[0,0,1,0,1,1,1, 0,1,0,0,1,0,1, 0,1,0,1,1,1,0],
    "poisson":[0,2,1,2,6,5,8, 1,0,1,3,2,5,7, 0,2,3,4,3,6,8],
}

def run(req,code=0):
    path.write_text(json.dumps(req,allow_nan=False))
    p=subprocess.run([exe,"glm",path],capture_output=True,text=True,timeout=15)
    assert p.returncode==code,(code,p.returncode,p.stderr,p.stdout[:400])
    if code==1:
        assert p.stderr and not p.stdout
        return
    return json.loads(p.stdout)

def vec(xs):
    return "c("+",".join(map(str,xs))+")"

def compare(family,offset):
    d=dict(x=x,y=ys[family],exposure=off)
    newdata=dict(x=[-1.5,0,2.5],exposure=[0.0,math.log(2),math.log(3)])
    req=dict(formula="y ~ x",family=family,data=d,newdata=newdata)
    if offset:
        req["offset"]="exposure"
    fit=run(req)
    assert fit["schema"]=="jmax.glm.v1" and fit["converged"] and not fit["warnings"]
    assert fit["family"]==family and fit["df"]==len(x)-2
    assert fit["link"]=={"binomial":"logit","poisson":"log"}[family]
    assert fit["score_inf"]<1e-6
    r=f"""
    d=data.frame(x={vec(x)},y={vec(d['y'])},exposure={vec(off)})
    nd=data.frame(x={vec(newdata['x'])},exposure={vec(newdata['exposure'])})
    m=glm(y~x{'+offset(exposure)' if offset else ''},data=d,family={family}(),
          control=glm.control(epsilon=1e-13,maxit=100))
    stopifnot(m$converged)
    v=c(coef(m),summary(m)$coef[,2],fitted(m),m$linear.predictors,residuals(m,type='deviance'),
        deviance(m),sum(residuals(m,type='pearson')^2),
        predict(m,nd,type='link'),predict(m,nd,type='response'))
    cat(sprintf('%.17g',v))
    """
    ref=subprocess.check_output(["Rscript","--vanilla","-"],input=r,text=True,timeout=30)
    values=fit["coefficients"]+fit["standard_errors"]+fit["fitted"]+fit["linear_predictor"]
    values+=fit["deviance_residuals"]+[fit["deviance"],fit["pearson_chisq"]]
    for key in ("link","mean"):
        values.extend(p[key] for p in fit["predictions"])
    errors=[abs(a-b)/max(1,abs(b)) for a,b in zip(values,map(float,ref.split()),strict=True)]
    assert max(errors)<1e-6,(family,offset,max(errors),errors.index(max(errors)))
    print(f"PASS {family} offset={offset} df={fit['df']} values={len(values)} error={max(errors):.4g}")
    unfinished=run({**req,"max_iter":1},2)
    assert not unfinished["converged"] and "iteration budget exhausted" in unfinished["warnings"]

with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp)/"model.json"
    for family in ys:
        for offset in [False,True]:
            compare(family,offset)
    binary=dict(formula="y ~ x",family="binomial",data={"x":[-2,-1,1,2],"y":[0,0,1,1]})
    separated=run(binary,2)
    assert not separated["converged"] and any("separation" in msg for msg in separated["warnings"])
    for invalid in [dict(family="gamma"),dict(max_iter=0),dict(level=0.9),
                    dict(offset="y"),dict(offset="missing"),dict(data=dict(x=x,y=ys["poisson"])),
                    dict(family="poisson",data=dict(x=x,y=[-1]+ys["poisson"][1:])),
                    dict(family="poisson",data=dict(x=x,y=[0.5]+ys["poisson"][1:]))]:
        run({**binary,**invalid},1)
print("PASS 4 R GLMs, 4 iteration warnings, separation and 8 rejected inputs")

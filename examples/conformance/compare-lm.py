#!/usr/bin/env python3
"""Run JMax and R against a fixed paired regression corpus. No R packages needed."""
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile

if not __debug__:
    raise RuntimeError("Enable Python assertions")
exe = Path(sys.argv[1]).resolve()
print("JMax SHA256",hashlib.sha256(exe.read_bytes()).hexdigest())
print(subprocess.check_output(["Rscript","--vanilla","-e","cat(R.version.string)"],text=True))
data = {
    "x":[1,2,3,4,5,6,7,8,None,10,11,12,13,14,15,16,17,18],
    "site":["north","west","east"]*5+["north",None,"east"],
    "y":[5.5,7.0,2.0,6.1,11.4,7.5,10.4,10.1,9.3,11.0,None,13.7,18.1,17.8,15.7,19.1,23.2,21.3],
}
newdata = {"site":["north","east","west","north"],"x":[2.1,6.3,17.9,None]}
# Input to R consists of fixed literals from this file. Do not interpret CLI output as code.
def rvector(values):
    return "c("+",".join("NA" if x is None else json.dumps(x) for x in values)+")"

def rframe(data):
    return "data.frame("+",".join(k+"="+rvector(v) for k,v in data.items())+")"

def run(req,valid=True):
    path.write_text(json.dumps(req,allow_nan=False))
    result=subprocess.run([exe,"lm",path],timeout=15,capture_output=True,text=True)
    if not valid:
        assert result.returncode==1 and result.stderr and not result.stdout,result
        return
    assert result.returncode==0,result.stderr
    return json.loads(result.stdout)

def compare(formula,levels,level):
    req=dict(formula=formula,level=level,data=data,newdata=newdata,
             factors={"site":levels} if levels else {})
    out=run(req)
    assert out["schema"]=="jmax.lm.v1"
    r=f"""
    d <- {rframe(data)}
    nd <- {rframe(newdata)}
    if ({'TRUE' if levels else 'FALSE'}) {{
        d$site <- factor(d$site,levels={rvector(levels)})
        nd$site <- factor(nd$site,levels={rvector(levels)})
    }}
    m <- lm({formula},d,na.action=na.omit)
    ci <- predict(m,nd,interval='confidence',level={level},se.fit=TRUE)
    pi <- predict(m,nd,interval='prediction',level={level})
    emit <- function(v) cat(paste(v,collapse=' '),'\\n')
    emit(names(coef(m)))
    emit(rownames(model.frame(m)))
    emit(as.integer(m$na.action))
    emit(sprintf('%.17g',c(coef(m),coef(summary(m))[,2],fitted(m),residuals(m),
          df.residual(m),sigma(m),qt((1+{level})/2,df.residual(m)),
          as.vector(t(cbind(ci$fit[,1],ci$se.fit,ci$fit[,2:3],pi[,2:3]))))))
    """
    rows=subprocess.check_output(["Rscript","--vanilla","-"],input=r,text=True,timeout=20).splitlines()
    assert out["columns"]==rows[0].split(),(out["columns"],rows[0])
    assert out["used_rows"]==list(map(int,rows[1].split()))
    assert out["omitted_rows"]==list(map(int,rows[2].split()))
    expected=rows[3].split()
    actual=out["coefficients"]+out["standard_errors"]+out["fitted"]+out["residuals"]
    actual.extend([out["df"],out["sigma"],out["critical"]])
    for sample in out["predictions"]:
        actual.extend([None]*6 if sample is None else
                      [sample["mean"],sample["se"],*sample["confidence"],*sample["prediction"]])
    worst=0
    for value,target in zip(actual,expected,strict=True):
        if target=="NA":
            assert value is None
        else:
            error=abs(value-float(target))/max(1,abs(float(target)))
            assert error<1e-9,(value,target,formula)
            worst=max(worst,error)
    print(f"PASS {formula} baseline={levels[0] if levels else '-'} level={level} df={out['df']} error={worst:.4g}")

with tempfile.TemporaryDirectory() as d:
    path=Path(d)/"study.json"
    for level in (0.90,0.95,0.99):
        compare("y ~ x",[],level)
        for levels in [["north","west","east"],["east","north","west"]]:
            compare("y ~ site + x",levels,level)
            compare("y ~ x * site",levels,level)
            compare("y ~ site + x + x:site",levels,level)
    base=dict(formula="y ~ x * site",data=data,factors={"site":["north","west","east"]})
    for change in [dict(level=1),dict(level=-1),dict(newdata={"x":[1],"site":["other"]}),
                   dict(data={**data,"x":[1]}),dict(data={**data,"x":[1]*18}),
                   dict(factors={"site":["east","east"]}),dict(formula="y ~ x * x"),
                   dict(formula="y ~ x + log(x)"),dict(formula="y ~ y"),dict(weights=[1])]:
        run({**base,**change},False)
print("PASS 21 paired R fits and 10 rejected requests")

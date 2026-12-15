"""Check migrations against exact counts, numeric controls and recorded reference programs."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import hashlib, json, math, platform, subprocess, sys, tempfile

TOL = 1e-11

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def close(a,b):
    if not math.isclose(a,float(b),abs_tol=TOL,rel_tol=TOL):
        raise ValueError((a,b))

def decode(groups):
    return sum(F(4**sum(mask),5**len(groups)) for mask in product([0,1],repeat=len(groups))
               if sum(k*v for k,v in zip(groups,mask))>=3)

independent=decode([1]*7)
burst=decode([3,4])
best=decode([2,2,2,1])
target=F(99,100)
shared=F(3,1000)
direct=sum(F(4**sum(m),5**7) for m in product([0,1],repeat=7) if max(sum(m[:3]),sum(m[3:]))>=3)
expected={
    "matlab/transfer.m":(target/(1-shared)-direct)/(independent-direct),
    "matlab/regime.m":(4*independent+burst)/5,
    "matlab/recover.m":(4*independent+best)/5,
    "octave/ceiling.m":(independent-target)/(independent-burst),
    "octave/energy.m":F(218,100)/independent,
    "wolfram/mixture.wl":(independent+burst)/2,
    "wolfram/rms.wl":math.sqrt(58)/1000,
    "julia/deadline":(1-shared)*(direct+(independent-direct)*F(98,100)),
    "julia/reserve":F(212,100),
    "r/offset.R":[0.1875,0.625,0.625],
    "r/slope.R":[0.5,0.5,0,0.25],
}
reject=["matlab/reject.m","octave/reject.m","wolfram/reject.wl","julia/external","r/reject.R"]

def replay(tool,jmax):
    refs=json.loads(Path("refs.json").read_text())["results"]
    report={"machine":platform.machine(),"os":platform.system(),"python":platform.python_version(),
            "runtime":subprocess.check_output([jmax,"--version"],text=True).strip(),
            "jmax_sha256":digest(jmax),"tool_sha256":digest(tool),"tolerance":TOL,
            "accepted":{},"rejected":{}}
    for name in reject+list(expected):
        dialect=name.split("/")[0]
        cmd=[tool,dialect,"cases/"+name]
        if dialect=="r":
            cmd.append("cases/r/data.json")
        result=subprocess.run(cmd,timeout=10,text=True,capture_output=True)
        report_item=json.loads(result.stdout)
        if result.stderr or report_item["dialect"]!=dialect:
            raise ValueError(result)
        if name in reject:
            if result.returncode!=1 or "target" in report_item or not report_item["unsupported"]:
                raise ValueError(result)
            for entry in report_item["unsupported"]:
                if min(entry["line"],entry["byte_column"])<1 or not entry["reason"]:
                    raise ValueError(entry)
            report["rejected"][name]=report_item
            continue
        if result.returncode or "unsupported" in report_item:
            raise ValueError(report_item)
        request=report_item["target"]
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/("model.json" if dialect=="r" else "study.jm")
            path.write_text(request["artifact"])
            raw=subprocess.check_output([jmax,request["command"],path],timeout=15,text=True).strip()
        ref=refs.get(name)
        if dialect=="r":
            actual=json.loads(raw)
            cols,coef,fitted=ref["stdout"].splitlines()
            if actual["columns"]!=cols.split(","):
                raise ValueError(actual)
            for a,b,c in zip(actual["coefficients"],coef.split(),expected[name],strict=True):
                close(a,b)
                close(a,c)
            for a,b in zip(actual["fitted"],fitted.split(),strict=True):
                close(a,b)
        else:
            close(float(raw),expected[name])
            if ref:
                close(float(raw),ref["stdout"])
        report["accepted"][name]={"target":request,"stdout":raw,"control":str(expected[name]),
            "reference":ref["runtime"] if ref else "arithmetic only"}
    return report

if __name__=="__main__":
    print(json.dumps(replay(*map(lambda p:Path(p).resolve(),sys.argv[1:])),indent=2,sort_keys=True))

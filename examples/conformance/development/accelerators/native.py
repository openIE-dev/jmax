"""Run against the development jmax network command. Outputs include full scored splits."""
from check import *
from hashlib import sha256
from tempfile import TemporaryDirectory
from subprocess import run
import os,sys,platform
exe=Path(sys.argv[1]).resolve()
kind=sys.argv[2]
result=dict(engines={},limits={},fallbacks=[],platform=[platform.system(),platform.machine()],
            binary=sha256(exe.read_bytes()).hexdigest(),automatic=kind)
with TemporaryDirectory() as tmp:
    path=Path(tmp)/"model.json"
    def execute(req,mode,reject=None,disable=False):
        data=req if isinstance(req,str) else json.dumps(req,separators=(",",":"))
        path.write_text(data)
        env=dict(os.environ)
        if disable:env["CUDA_VISIBLE_DEVICES"]="-1"
        p=run([exe,"network",path,"--backend",mode],timeout=100,env=env,capture_output=True,text=True)
        if reject:
            require(p.returncode in (1,2) and reject in p.stderr and not p.stdout and "panicked" not in p.stderr,p.stderr[:250])
            return p.stderr.strip()
        require(p.returncode==0,p.stderr[:300])
        return json.loads(p.stdout)
    for backend in dict.fromkeys(["cpu",kind]):
        mode=BACKENDS[backend][0]
        group=result["engines"][backend]={}
        for seed in SEEDS:
            req=case(seed)
            report=execute(req,mode)
            comp=validate(report,backend,seed)
            print(backend,seed,report["execution"],comp,flush=True)
            group[str(seed)]=dict(report=report,comparison=comp)
            for row in req["test"]: row[-1]=1-row[-1]
            altered=execute(req,mode)
            require(all(altered[k]==report[k] for k in ["loss","weights","temperature","validation_nll"])
                    and altered["raw"]["brier"]!=report["raw"]["brier"],"leakage")
        rejected={key:execute(req,mode,reason) for key,req,reason in boundaries()}
        accepted=execute(at_limit(),mode)
        validate_limit(accepted)
        result["limits"][backend]=dict(rejected=rejected,accepted=accepted)
    auto=execute(case(719),"auto")
    require(auto["execution"]==result["engines"][kind]["719"]["report"]["execution"],"automatic device")
    if kind=="cpu":
        execute(case(719),"gpu","GPU unavailable")
        execute(case(719),"cuda","CUDA unavailable")
    else:
        validate(auto,kind,719)
    if kind in ("cpu","cuda"):
        if kind=="cuda":
            execute(case(719),"cuda","CUDA device unavailable",True)
            auto=execute(case(719),"auto",disable=True)
        reason=auto.pop("fallback")
        require(auto==result["engines"]["cpu"]["719"]["report"],"not a CPU replay")
        result["fallbacks"].append(dict(backend="cpu",reason=reason,strict=True))
replay(result)
Path(sys.argv[3]).write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")

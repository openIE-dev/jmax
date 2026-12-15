"""Recompute neural accelerator acceptance from the independent Autograd controls."""
from pathlib import Path
import json,math
ROOT=Path(__file__).resolve().parent
SEEDS=(719,20261215)
BACKENDS={"cpu":("cpu","Rust"),"metal":("gpu","Metal"),"cuda":("cuda","CUDA"),
          "webgpu":("webgpu","WebGPU"),"wasm":("cpu","WebAssembly")}

def require(condition,name):
    if not condition:
        raise ValueError(name)

def case(seed):
    return json.loads((ROOT/f"input-{seed}.json").read_text())

def compare(actual,ref,tol,label=""):
    if isinstance(ref,dict):
        require(isinstance(actual,dict) and set(actual)==set(ref),label+" fields")
        children=[compare(actual[k],v,tol,label+"."+k) for k,v in ref.items()]
    elif isinstance(ref,list):
        require(isinstance(actual,list) and len(actual)==len(ref),label+" length")
        children=[compare(x,y,tol,f"{label}[{i}]") for i,(x,y) in enumerate(zip(actual,ref))]
    else:
        require(type(actual) in (int,float) and math.isfinite(actual),label+" finite")
        limit=0 if type(ref) is int or label.endswith((".temperature",".accuracy")) else tol
        error=abs(actual-ref)
        require(error<=limit,f"{label} expected {ref}, got {actual}")
        return (1,error)
    return sum(x for x,_ in children),max(e for _,e in children)

def validate(doc,kind,seed):
    backend,api=BACKENDS[kind]
    info=doc["execution"]
    req=case(seed)
    require((info["backend"],info["api"])==(backend,api),str(info))
    require(info["batches"]==req["epochs"]+3 and doc.get("fallback") is None,"batch count or fallback")
    require(doc["features"]==req["features"] and doc["hidden"]==req["hidden"] and
            doc["temperatures"]==req["temperatures"] and doc["schema"]=="jmax.network.report.v1","metadata")
    if backend=="cpu":
        require(info["precision"]=="f64" and info["device_type"]=="Cpu","cpu")
    else:
        require(info["device_type"] in ("DiscreteGpu","IntegratedGpu","BrowserGpu") and
                info["precision"]=="f32 + f64 reduction" and info["adapter"].strip() and
                not any(tag in info["adapter"].lower() for tag in ["software","swiftshader","llvmpipe","lavapipe"]),"hardware")
    ref=json.loads((ROOT/f"reference-{seed}.json").read_text())
    fd=ref.pop("finite_difference")
    tol=1e-9 if backend=="cpu" else 1e-5
    n,err=compare({k:doc[k] for k in ref},ref,tol)
    m,d=compare(doc["first_gradient"],fd,max(1e-8,tol))
    return dict(fields=n,maximum_error=err,tolerance=tol,finite_differences=m,finite_error=d)

def boundaries():
    req=case(719)
    rows=[[0,0,0,0]]*65536
    yield "rows",dict(req,train=rows+[rows[0]],epochs=1),"capacity"
    yield "output",dict(req,features=[f"x{i}" for i in range(13)],hidden=17,weights=[0]*256,
                        train=[[0]*14]*(4194304//257+1),epochs=1),"capacity"
    yield "compute",dict(req,epochs=10000,train=rows[:1000]),"work limit"
    yield "parameters",dict(req,hidden=64,weights=[0]*321),"limit 256"
    yield "file"," "*8388609,"8 MiB"

def at_limit():
    # Max rows at the small model width, two training passes. Expected logit zero initially.
    req=case(719)
    return dict(req,epochs=1,train=[[0,0,0,k%2] for k in range(65536)],weights=[0]*21)

def validate_limit(report):
    require(report["execution"]["batches"]==4,"incomplete limit run")
    require(report["weights"]==[0]*21 and report["loss"][0]==report["loss"][1]
            and abs(report["loss"][0]-math.log(2))<1e-10,"boundary loss")
    require(report["raw"]["probabilities"]==[0.5]*64,"boundary score")

def replay(data):
    selected=data["automatic"]
    expected={"cpu":{"cpu"}, "cuda":{"cpu","cuda"}, "metal":{"cpu","metal"},
              "webgpu":{"webgpu","wasm"}}
    require(selected in expected and set(data["engines"])==set(data["limits"])==expected[selected],"backend set")
    require(len(data["fallbacks"])==(0 if selected=="metal" else 1),"fallback coverage")
    for kind,group in data["engines"].items():
        require(set(group)=={str(seed) for seed in SEEDS},"missing seeds")
        for seed in SEEDS:
            row=group[str(seed)]
            require(row["comparison"]["fields"]==300 and row["comparison"]["finite_differences"]==21,"dimensions")
            require(validate(row["report"],kind,seed)==row["comparison"],"changed comparisons")
        require(set(data["limits"][kind]["rejected"])=={k for k,_,_ in boundaries()},"missing boundary")
        for key,_,reason in boundaries():
            require(reason in data["limits"][kind]["rejected"][key],key)
        validate_limit(data["limits"][kind]["accepted"])
        info=dict(data["limits"][kind]["accepted"]["execution"],batches=35)
        require(all(info==row["report"]["execution"] for row in group.values()),"limit device")
    require(data["automatic"] in data["engines"],"automatic")
    for note in data["fallbacks"]:
        require(note["backend"]=="cpu" and note["reason"] and note["strict"],"fallback")

if __name__=="__main__":
    import sys
    for fname in sys.argv[1:]:
        data=json.loads(Path(fname).read_text())
        replay(data)
        print(fname,"PASS",*data["engines"])

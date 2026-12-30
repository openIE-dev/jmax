"""JMax 0.1.34-rc.12 neural classifier replay. Optional --gpu requires physical hardware."""
from argparse import ArgumentParser
from copy import deepcopy
from hashlib import sha256
import json
import math
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

ROOT=Path(__file__).parent
SEEDS=(719,20261215)
VERSION="0.1.34-rc.12"


def check(ok,message):
    if not ok:
        raise ValueError("Network "+message)


def compare(actual,expected,tol,path=""):
    if isinstance(expected,dict):
        check(isinstance(actual,dict) and set(actual)==set(expected),path+" fields")
        return sum(compare(actual[k],v,tol,path+"."+k) for k,v in expected.items())
    if isinstance(expected,list):
        check(isinstance(actual,list) and len(actual)==len(expected),path+" length")
        return sum(compare(a,b,tol,path+"["+str(i)+"]") for i,(a,b) in enumerate(zip(actual,expected)))
    check(type(actual) in (int,float) and math.isfinite(actual),path+" invalid")
    if type(expected) is int or path.endswith((".temperature",".accuracy")):
        check(actual==expected,path+" exact")
    else:
        check(abs(actual-expected)<=tol,path+" outside tolerance")
    return 1


def fixture(seed):
    return [json.loads((ROOT/f"{s}-{seed}.json").read_text()) for s in ("input","reference")]


def validate(runs,gpu):
    count=0
    check(len(runs)==len(SEEDS),"missing seed")
    for seed,run in zip(SEEDS,runs):
        case,reference=fixture(seed)
        check(run["seed"]==seed,"wrong seed")
        finite=reference.pop("finite_difference")
        compare(reference["first_gradient"],finite,1e-8)
        saved=None
        for backend in (("cpu","gpu") if gpu else ("cpu",)):
            doc=run[backend]
            info=doc["execution"]
            check(doc["schema"]=="jmax.network.report.v1" and doc["hidden"]==case["hidden"]
                  and doc["features"]==case["features"] and doc["temperatures"]==case["temperatures"],"model metadata")
            check(info["backend"]==backend and info["batches"]==case["epochs"]+3,"wrong backend or batch count")
            if backend=="gpu":
                check(info["device_type"] in ("DiscreteGpu","IntegratedGpu") and info["api"] in ("Vulkan","Metal","Dx12")
                      and info["adapter"].strip() and info["precision"]=="f32 + f64 reduction","hardware proof")
                check(not any(s in info["adapter"].lower() for s in ("llvmpipe","swiftshader","lavapipe","software")),"software fallback")
            else:
                check(info["device_type"]=="Cpu" and info["precision"]=="f64","CPU precision")
            values={k:doc[k] for k in reference}
            tol=1e-9 if backend=="cpu" else 1e-5
            count+=compare(values,reference,tol)
            count+=compare(values["first_gradient"],finite,max(tol,1e-8))
            if saved is not None:
                count+=compare(values,saved,tol)
            saved=values
    return count


def main():
    parser=ArgumentParser()
    parser.add_argument("binary",type=Path)
    parser.add_argument("--gpu",action="store_true")
    parser.add_argument("--cpu-only-build",action="store_true")
    parser.add_argument("--save",type=Path)
    args=parser.parse_args()
    exe=args.binary.resolve()
    check(subprocess.check_output([exe,"--version"],text=True).strip()=="jmax "+VERSION,"version")
    runs=[]
    with TemporaryDirectory() as tmp:
        src=Path(tmp)/"case.json"
        out=Path(tmp)/"result.json"
        def execute(data,mode="cpu",reject=False,extra=()):
            src.write_text(data if isinstance(data,str) else json.dumps(data))
            proc=subprocess.run([exe,"network",src,"--backend",mode,*extra],capture_output=True,timeout=60)
            if reject:
                check(proc.returncode in (1,2) and b"error" in proc.stderr and b"panicked" not in proc.stderr and not proc.stdout,"rejection "+mode)
                return
            check(proc.returncode==0,str(proc.stderr[:500]))
            return json.loads(proc.stdout)
        for seed in SEEDS:
            case,_=fixture(seed)
            row={"seed":seed}
            for mode in (("cpu","gpu") if args.gpu else ("cpu",)):
                result=execute(case,mode,extra=("--out",out))
                check(json.loads(out.read_text())==result,"report mismatch")
                execute(case,mode,True,("--out",out))
                check(json.loads(out.read_text())==result,"overwritten report")
                out.unlink()
                row[mode]=result
                changed=deepcopy(case)
                for x in changed["test"]:
                    x[-1]=1-x[-1]
                alternate=execute(changed,mode)
                for key in ("loss","first_gradient","final_gradient","weights","temperature","validation_nll"):
                    check(result[key]==alternate[key],"test labels affected "+key)
                check(result["raw"]["probabilities"]==alternate["raw"]["probabilities"] and
                      result["raw"]["brier"]!=alternate["raw"]["brier"],"test isolation")
                changed=deepcopy(case)
                for x in changed["validation"]:
                    x[-1]=1-x[-1]
                alternate=execute(changed,mode)
                check(result["weights"]==alternate["weights"] and result["raw"]==alternate["raw"]
                      and result["validation_nll"]!=alternate["validation_nll"],"validation isolation")
            runs.append(row)
        for changes in ({"hidden":0},{"hidden":99},{"weights":[1]},{"bins":1},{"train":[]},
                        {"test":[[1,2,3,0.1]]},{"validation":[]},{"rate":0},{"epochs":10001},
                        {"temperatures":[-1]},{"features":["a","a","b"]},{"x":1}):
            execute({**case,**changes},reject=True)
        execute('{"bins":10,'+json.dumps(case)[1:],reject=True)
        execute(case,"other",True)
        if args.cpu_only_build:
            execute(case,"gpu",True)
    count=validate(runs,args.gpu)
    if args.save:
        args.save.write_text(json.dumps(dict(version=VERSION,binary=sha256(exe.read_bytes()).hexdigest(),
                                             runs=runs,comparisons=count),indent=2)+"\n")
    if args.gpu:
        print("HARDWARE",json.dumps(runs[0]["gpu"]["execution"],sort_keys=True))
    print("PASS neural", "CPU+GPU" if args.gpu else "CPU",count,"comparisons, 2 seeds, split isolation, 14 rejections and no overwrite",sha256(exe.read_bytes()).hexdigest())


if __name__=="__main__":
    main()

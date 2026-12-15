"""Run actual manual fences in fresh workspaces. No shell or user startup files."""
from pathlib import Path
import argparse
import hashlib
import json
import math
import os
import re
import shlex
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from inputs import create

ROOT = Path(__file__).resolve().parents[3]
PAGES = ("hello", "tutorial/index", "cookbook/index", "reference/numerics",
         "reference/simulation", "reference/selection", "reference/iteration",
         "reference/matrix", "reference/arrays")
COMMANDS = set("""eval run plot grad minimize fit heat verify df convert repl cheb interp eigvals
rrqr geneig expm sqrtm logm eigs lusolve einsum lowrank nmf forecast kalman wavelet quad quad2
quad3 sde ode bvp fno solve-system fsolve lsq dsolve spectrogram stress modal topopt lbm stokes
advect inverse-design bench energy root""".split())

def digest(b):
    return hashlib.sha256(b).hexdigest()

def require(ok, why):
    if not ok:
        raise ValueError(why)

def cases():
    pages = [Path("docs/src",p+".md") for p in PAGES]
    pages += [Path("examples",name,"README.md") for name in ("optimization","symbolic")]
    for page in pages:
        source = (ROOT/page).read_text(encoding="utf-8")
        files = {}
        for n,(kind,body) in enumerate(re.findall(r"^```(\w*)\n(.*?)^```",source,re.M|re.S),1):
            key = f"{page}:{n}"
            if kind=="csv":
                files["fit.csv" if "tutorial" in page.parts else "sales.csv"] = body
                continue
            if kind in ("text","jmax"):
                if page.name=="hello.md":
                    files["hello.jmax"]=body
                elif "tutorial" in page.parts:
                    files["signal.jmax" if "plot line" in body else "model.jmax"]=body
                else:
                    plot="plot bar" in body
                    target="revenue.jm" if plot else "recipe.jm"
                    yield key,["plot" if plot else "run",target],{target:body}
                continue
            require(kind in ("sh","bash"),key)
            for i,line in enumerate(body.replace("\\\n"," ").splitlines(),1):
                words=shlex.split(line,comments=True)
                if not words:
                    continue
                if words[0]=="python3" and "examples/conformance/compare-shared.py" in words:
                    continue  # Requires two historic releases, tracked separately.
                require(words==["jmax"] or words[0]=="jmax" and words[1] in COMMANDS,(key,line))
                yield f"{key}.{i}",words[1:],dict(files)

def verify(args,text,d):
    cmd=args[0] if args else "repl"
    require(text and not re.search(r"(?im)^\s*(?:error:|error reading|compile error|warning: no|failed:|panic)|\b(?:NaN|Infinity)\b",text),text[:180])
    if cmd=="run" and args[-1].endswith(".jmax"):
        require(float(text)==5,text)
    if cmd=="repl":
        require(re.search(r"(?m)^\s*5(?:\.0)?\s*$",text),text)
    if cmd=="verify":
        require('CAS residual = "0"' in text and 'Lean "verified"' in text,text)
    if cmd=="fit":
        for k,v in (("a",2),("b",.25)):
            num=float(re.search(rf"\b{k} = ([0-9.eE+-]+)",text).group(1))
            require(math.isclose(num,v,abs_tol=1e-6),text)
    if cmd=="grad":
        require("2.087498" in text and "1.69" in text,text)
    if cmd=="eval":
        markers={"gamma(0.5)":"1.77245385","det([[2,1],[1,3]])":"5","integrate(x^2, x)":"1/3*x^3",
                 "integrate(x^2,x)":"1/3*x^3","expand((x+1)^2-x^2)":"1 + 2*x","solve(x^2-1,x)":"x = -1",
                 "d/dx (sin(x)*x^2)":"cos(x)*x^2","max(poisson_grid(24,100.0))":"7.35708",
                 "modal_freqs(40,12,4)":"53.24"}
        if args[1] in markers:
            require(markers[args[1]] in text,text)
    if cmd=="df" and "sales.csv" in args:
        require("NY" in text and "210" in text,text)
    if cmd=="run" and args[-1]=="recipe.jm":
        src=(d/args[-1]).read_text()
        if "let mag = fft" in src:
            values=json.loads(text)
            require(len(values)==2 and all(abs(x-128)<1e-9 for x in values),text)
        if "let p90" in src:
            values=json.loads(text)
            require(len(values)==4 and all(abs(a-b)<1e-8 for a,b in zip(values,[18,math.sqrt(182),15.5,32.5])),text)
    if "--newton" in args:
        require(all(abs(float(re.search(rf"\b{a} = ([0-9.eE+-]+)",text).group(1))-1)<1e-7 for a in "xy"),text)
    for flag in ("--plot","--contour","--out"):
        if flag in args:
            require((d/args[args.index(flag)+1]).is_file(),args)
    if cmd=="plot" and "--html" not in args:
        require(list(d.glob("*.svg")),text)
    for path in d.glob("*.svg"):
        tree=ET.parse(path)
        require(tree.getroot().tag.endswith("svg") and len(list(tree.iter()))>3,path.name)
        if "signal.jmax" in args:
            svg=path.read_text()
            require(all(s in svg for s in ["damped sine","amplitude"]),svg[:120])

def execute(exe,lean,out,release):
    out.mkdir(parents=True,exist_ok=True)
    records=[]
    for key,args,files in cases():
        with tempfile.TemporaryDirectory() as work:
            d=Path(work)
            create(d)
            for name,body in files.items():
                (d/name).write_text(body,encoding="utf-8")
            env=dict(HOME=work,TMPDIR=work,NO_COLOR="1",PATH=work)
            if args and args[0]=="verify":
                env["PATH"]=str(lean.parent)
            r=subprocess.run([exe,*args],cwd=d,env=env,text=True,capture_output=True,
                             input="det([[2,1],[1,3]])\n" if not args else "",timeout=120)
            text=(r.stdout+"\n"+r.stderr).strip().replace(work,"<work>")
            state="pass"
            try:
                require(r.returncode==0,(args,r.returncode,text[:160]))
                verify(args,text,d)
                if "--html" in args:
                    name=args[args.index("--html")+1]
                    folder=d/name
                    page=(folder/"index.html").read_text()
                    if release and "pkg NOT found" in text:
                        state="missing viewer"
                    else:
                        require('figure_0.svg' in page and (folder/'figure_0.svg').is_file(),text[-150:])
                        shutil.copytree(folder,out/name,dirs_exist_ok=True)
            except Exception as error:
                print("FAIL",key,args,str(error)[:200],flush=True)
                state="failed"
            signature=json.dumps([args,files],sort_keys=True).encode()
            records.append(dict(key=key,source=digest(signature),command=args[0] if args else "repl",state=state,
                                exit=r.returncode,output=" ".join(text.split())[:150],
                                svg=sorted(x.name for x in d.glob("*.svg"))))
    result={"native":digest(exe.read_bytes()),"lean":subprocess.check_output([lean,"--version"],text=True).strip(),
            "published":release,"cases":records}
    (out/"result.json").write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n")
    print(len(records),"commands",sum(x["state"]=="pass" for x in records),"passed",flush=True)
    require(all(x["state"]!="failed" for x in records),"failed command")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("jmax",type=Path)
    p.add_argument("lean",type=Path)
    p.add_argument("out",type=Path)
    p.add_argument("--published",action="store_true")
    a=p.parse_args()
    execute(a.jmax.resolve(),a.lean.resolve(),a.out.resolve(),a.published)

"""Reproduce a wide spectrum under a bounded address space on Linux."""
from pathlib import Path
import sys, json, subprocess, tempfile, resource, platform, hashlib
j=Path(sys.argv[1]).resolve()
def ceiling():
    if sys.platform=="linux":
        resource.setrlimit(resource.RLIMIT_AS,(512<<20,512<<20))
with tempfile.TemporaryDirectory() as d:
    f=Path(d)/"wide.csv"
    def run(cmd,success=True):
        p=subprocess.run([j,cmd,f],capture_output=True,text=True,timeout=30,preexec_fn=ceiling)
        if p.returncode<0 or (p.returncode==0)!=success: raise RuntimeError((cmd,p.returncode,p.stderr[:90]))
        return p.stdout if success else p.stderr
    f.write_text("1 "*65536)
    rank=run("rank")
    sigma=float(run("svd").splitlines()[-1])
    if not rank.strip().endswith("= 1") or abs(sigma-256)>1e-9: raise ValueError(rank)
    f.write_text("1 "*1000001)
    for op in ["svd","rank","pinv"]:
        if "one million" not in run(op,False): raise ValueError(op)
    with f.open("wb") as s: s.truncate(32*1024*1024+1)
    if "32 MiB" not in run("rank",False): raise ValueError("file bound")
    print(json.dumps(dict(executable=hashlib.sha256(j.read_bytes()).hexdigest(),platform=platform.machine(),columns=65536,rank=1,sigma=sigma,rejections=4,address_space_mib=512 if sys.platform=="linux" else None)))

"""Replay multi-edit sessions, including a failed edit, undo and a new workspace."""
import hashlib
import json
import platform
from pathlib import Path
import subprocess
import sys
import tempfile

PINS={
    ("Linux","x86_64"):"36df12f1874e5e91530a69dc3c80519bf16f6735ede8d20a8896409385c4b2d6",
    ("Linux","aarch64"):"26b3e08bae39688c164ec507674ed0a8648e41f23758ef007c0d53a2db5b7fb2",
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def frame(operation,source=None):
    args=dict(op=operation)
    if source is not None:
        args["source"]=source
    return (json.dumps(args,ensure_ascii=False,separators=(',',':'))+'\n').encode()


def main(exe):
    if not __debug__ or sha(exe.read_bytes())!=PINS[platform.system(),platform.machine()]:
        raise ValueError("Use the pinned native Linux rc.25 executable")
    report={}
    with tempfile.TemporaryDirectory() as root:
        def run(payload,mode="direct",limits=None):
            args=[] if mode=="direct" else ["--isolate","--address-bytes","268435456",
                *[s for k,n in (limits or {}).items() for s in ('--'+k,str(n))],
                *(["--stream"] if mode=="stream" else []),"--"]
            return subprocess.run([exe,*args,"session","--json"],cwd=root,input=payload,
                capture_output=True,env={"PATH":"","HOME":root,"LANG":"C"},timeout=35)
        def ok(result):
            assert result.returncode==0 and not result.stderr, (result.returncode,result.stderr[:150])
            return list(map(json.loads,result.stdout.splitlines()))
        # Record the known parser diagnostic issue separately. Do not weaken
        # content filtering or mistake the withheld output for a budget refusal.
        incomplete=frame("replace","1+")
        assert "unexpected token: Eof" in ok(run(incomplete))[0]["error"]
        withheld=[]
        for mode in ("batch","stream"):
            refusal=run(incomplete,mode)
            assert refusal.returncode!=0 and not refusal.stdout and b"sensitive content withheld" in refusal.stderr
            assert ok(run(frame("replace","6*7"),mode))[0]["result"]["numeric"]==42
            withheld.append(mode)
        for case,expr,value in [("scalar","6*7",42),("range","sum(i for i in 1..=10)",55),
                                ("vector","sum([2,3,5])",10)]:
            initial="let base = "+expr
            edit="base+1"
            payload=b''.join([frame("replace",initial),frame("append",edit),frame("replace","unknownVariable+1"),
                              frame("source"),frame("fresh"),frame("undo"),frame("source"),
                              frame("append","base+2"),frame("reset"),frame("source"),
                              frame("replace","base"),frame("replace","6*7")])
            first=run(payload)
            rows=ok(first)
            assert len(rows)==12 and [i for i,r in enumerate(rows) if not r["ok"]]==[2,10],case
            assert rows[3]["source"]==initial+'\n'+edit and rows[6]["source"]==initial and rows[9]["source"]==""
            assert rows[8]["cleared"] and [rows[i]["result"]["numeric"] for i in [1,4,7,11]]==[value+1,value+1,value+2,42]
            modes={}
            for mode in ("batch","stream"):
                limits={"input-bytes":len(payload),"output-bytes":len(first.stdout)}
                def valid(bounds):
                    r=run(payload,mode,bounds)
                    if r.returncode==0:
                        assert r.stdout==first.stdout and not r.stderr, (case,mode,bounds)
                        return True
                    assert r.returncode==2 and b'budget' in r.stderr.lower(),(case,mode,bounds,r.stderr[:150])
                    assert first.stdout.startswith(r.stdout) and (not r.stdout or r.stdout.endswith(b'\n'))
                    assert mode=="stream" or not r.stdout
                    return False
                assert valid(limits)
                for key,high in [("work",2**20),("depth",256),("heap-bytes",2**24)]:
                    low=0
                    assert valid({key:high})
                    while low+1<high:
                        mid=(low+high)//2
                        if valid({key:mid}):high=mid
                        else:low=mid
                    limits[key]=high
                assert valid(limits)
                for _ in range(2):
                    for key,n in limits.items():
                        assert n>1 and not valid(limits|{key:n-1}),(case,mode,key,n)
                        assert valid(limits)
                modes[mode]=limits
            report[case]=dict(input=sha(payload),response=sha(first.stdout),frames=len(rows),limits=modes)
    print(json.dumps(dict(binary=sha(exe.read_bytes()),cases=report,withheld=withheld),indent=2,sort_keys=True))


if __name__=="__main__":
    main(Path(sys.argv[1]).resolve())

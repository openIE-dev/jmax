"""Replay identical requests on CLI, MCP and the browser engine, without network."""
from pathlib import Path
import subprocess, json, sys, hashlib, tempfile, os

def require(ok, context):
    if not ok:
        raise ValueError(context)

def digest(file):
    return hashlib.sha256(Path(file).read_bytes()).hexdigest()

def replay(exe, module, wasm):
    cases = [
        ("negative", "hann(-1)", "window length"),
        ("fractional", "blackman(1.25)", "window length"),
        ("length", "hamming(1000001)", "window length"),
        ("product", "matmul(ones(1001,1),ones(1,1001))", "million"),
        ("compute", "matmul(ones(150,150),ones(150,150))", "Iteration budget"),
        ("result", "hann(262145)", "result size"),
        ("nesting", "("*33+"1"+")"*33, "nesting"),
        ("operators", "1+"*65+"1", "depth")
    ]
    valid = "sum(hann(1))"
    lines=[]
    for key, expr, reason in cases:
        for case, text in [(key,expr), (key+"-after",valid)]:
            out = subprocess.run([exe,"eval",text],capture_output=True,text=True,timeout=25)
            if case == key:
                require(out.returncode>0 and not out.stdout and reason in out.stderr,(case,out.stderr[:200]))
            else:
                require(out.returncode==0 and float(out.stdout)==1,case)
            lines.append(json.dumps(dict(jsonrpc="2.0",id=case,method="tools/call",
                            params=dict(name="eval",arguments=dict(expr=text)))))
    proc = subprocess.run([exe,"mcp"],input="\n".join(lines)+"\n",capture_output=True,text=True,timeout=60,check=True)
    replies = list(map(json.loads,proc.stdout.splitlines()))
    require(len(replies)==2*len(cases) and not proc.stderr, "MCP transcript")
    for i,(key,_,reason) in enumerate(cases):
        err,good=replies[2*i:2*i+2]
        require(err["id"]==key and err["result"]["isError"] is True and reason in str(err),str(err)[:200])
        require(good["id"]==key+"-after" and good["result"]["isError"] is False and
                float(good["result"]["content"][0]["text"])==1,key)
    with tempfile.TemporaryDirectory() as tmp:
        f=Path(tmp)/"oversize.jm"
        f.write_bytes(b"#"+b"x"*1499998+"é".encode())
        for mode in ("fmt","run"):
            p=subprocess.run([exe,mode,f],capture_output=True,timeout=10)
            require(p.returncode>0 and not p.stdout and b"Source byte limit" in p.stderr,mode)
    js = r"""
    import fs from 'node:fs';
    import {pathToFileURL} from 'node:url';
    import assert from 'node:assert/strict';
    const j=await import(pathToFileURL(process.argv[1]));
    j.initSync({module:fs.readFileSync(process.argv[2])});
    const run=s=>JSON.parse(j.session_workspace(42,s));
    const control="let x = 6 * 7\nx";
    assert.equal(run(control).result.numeric,42);
    const inputs=JSON.parse(fs.readFileSync(0,'utf8'));
    inputs.push(['tokens','1,'.repeat(100001),'Token limit']);
    inputs.push(['bytes',' '.repeat(1500001),'byte limit']);
    for (const [key,s,reason] of inputs){
        const err=run(s);
        assert.equal(err.ok,false,key);
        assert(err.error.includes(reason),key+' '+err.error);
        const after=run(control);
        assert.equal(after.result.numeric,42);
        assert.equal(after.session.reused,1);
    }
    assert.equal(run('sum(hann(1))').result.numeric,1);
    """
    subprocess.run(["node","--input-type=module","-e",js,module,wasm],input=json.dumps(cases),
                   text=True,check=True,timeout=45)
    return dict(native=digest(exe),wasm=digest(wasm),bindings=digest(module),
                cases=[k for k,*_ in cases],cli_recovered=len(cases),mcp_recovered=len(cases),
                session_reused=len(cases)+2,oversized_file=["fmt","run"])
if __name__=="__main__":
    print(json.dumps(replay(*map(Path, map(os.path.abspath,sys.argv[1:]))),indent=2,sort_keys=True))

"""Exercise budgets and sensitive-input handling with synthetic local data only."""
from pathlib import Path
import hashlib,os,tempfile,sys,json,subprocess
if not __debug__:raise RuntimeError("enable assertions")
exe=Path(sys.argv[1]).resolve()
names=json.loads(Path(sys.argv[2]).read_text())['help']
assert len(names)==99
def run(*argv,data=b''):
    p=subprocess.run([exe,*argv],input=data,capture_output=True,timeout=40)
    assert b"EXAMPLE_ONLY" not in p.stdout+p.stderr
    return p
def refused(*args,data=b''):
    p=run(*args,data=data)
    assert p.returncode==2 and not p.stdout,(args,p.stdout[:70],p.stderr[:70])
markers=["database_url=EXAMPLE_ONLY","signingKey\u00a0=EXAMPLE_ONLY","pass\u200bword:EXAMPLE_ONLY","Bearer\u202fEXAMPLE_ONLY"]
with tempfile.TemporaryDirectory() as d:
    os.chdir(d)
    Path("one.csv").write_bytes(b'1,2')
    Path("two.csv").write_bytes(b'3,4')
    for name in [*names,""]:
        args=name.split()
        for marker in markers:refused(*args,marker)
        refused("--isolate","--input-bytes","5","--input","one.csv","--input","two.csv","--",*args)
    for value in ["0","-1","8388609","1e3","18446744073709551616"]:
        refused("--isolate","--input-bytes",value,"--","eval","42")
    refused("--isolate","--input-bytes","3","--input-bytes","6","--","eval","42")
    for mode in ([],["--stream"]):
        for args,data in [([],b'42\n'),(["session","--json"],b'{"op":"append","source":"42"}\n'),
            (["mcp"],b'{"id":1,"method":"ping"}\n')]:
            base=["--isolate",*mode,"--input","one.csv","--input-bytes"]
            refused(*base,str(2+len(data)),"--",*args,data=data)
            p=run(*base,str(3+len(data)),"--",*args,data=data)
            assert p.returncode==0 and p.stdout,(p.returncode,p.stderr[:120])
    for value in ["0","1","31"]:
        refused("energy","--cpu-seconds",value)
    refused("energy","--cpu-seconds","2","--device-seconds","2")
    refused("energy","--cpu-seconds","2","--max-n","16")
    p=run("--isolate","--input","one.csv","--input","two.csv","--input-bytes","6","--","eval","42")
    assert p.returncode==0 and p.stdout.strip()==b'I64(42)'
print(json.dumps(dict(binary=hashlib.sha256(exe.read_bytes()).hexdigest(),denied_files=100,
                      denied_markers=400,invalid_options=6,stdin_boundaries=6,cpu_invalid=5,recovery=42)))

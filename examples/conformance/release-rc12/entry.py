"""Exercise native entry refusals at startup, distinct from solver work tests."""
from pathlib import Path
import hashlib,json,os,subprocess,sys,tempfile
exe=Path(sys.argv[1]).resolve()
names=json.loads(Path(sys.argv[2]).read_text())["help"]
if not __debug__ or len(set(names))!=99:raise ValueError("expected 99 names")
checks={}
cases=json.loads(Path(__file__).with_name("entry_cases.json").read_text())
assert set(cases)==set(names)|{"repl"}
with tempfile.TemporaryDirectory() as home:
    for file in ("calibration.jm","study.jm"):Path(home,file).write_text("let x=2+3\nx*2\n")
    def run(args,**env):
        return subprocess.run([exe,*args],cwd=home,input=b"",capture_output=True,timeout=12,
                              env=dict(HOME=home,TMPDIR=home,PATH="",**env))
    for key,code,err in [("JMAX_WORK_LIMIT",78,b"execution work"),("JMAX_DEPTH_LIMIT",79,b"call depth"),
                         ("JMAX_HEAP_BYTES",80,b"JMax heap")]:
        for n,args in cases.items():
            for attempt in range(2):
                p=run(args,**{key:"1"})
                assert p.returncode==code and not p.stdout and p.stderr==b"error: "+err+b" budget exceeded\n", (n,key,p.returncode,p.stderr[:80])
        checks[key]=dict(exit=code,entries=len(names)+1,repeats=2)
        assert all(f.name in ("study.jm","calibration.jm") and f.read_text()=="let x=2+3\nx*2\n" for f in Path(home).iterdir())
        assert run(["eval","6*7"]).stdout.strip()==b"I64(42)"
print(json.dumps(dict(binary=hashlib.sha256(exe.read_bytes()).hexdigest(),checks=checks,recovery=42)))

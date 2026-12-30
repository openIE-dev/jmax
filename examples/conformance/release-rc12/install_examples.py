"""Run the printed rc.12 arguments on temporary inputs without executing shell text."""
from pathlib import Path
import hashlib,json,os,re,shlex,subprocess,sys,tempfile
exe=Path(sys.argv[1]).resolve()
if not __debug__:raise ValueError("assertions required")
doc=Path(sys.argv[2]).read_text()
blocks=re.findall(r"(?ms)^```(sh|json)\n(.+?)^```",doc)
session=next(b.encode() for k,b in blocks if k=="json" and "let marker = 41" in b)
seen={}
with tempfile.TemporaryDirectory() as d:
    os.chdir(d)
    Path("sensor.csv").write_text("1,2,3")
    for kind,block in blocks:
        if kind!="sh" or not block.startswith("~/.local/share/jmax-preview/jmax --isolate "):continue
        args=shlex.split(block)[1:]
        data=b''
        if "session" in args:data=session
        if "mcp" in args:data=b'{"id":1,"method":"tools/call","params":{"name":"stats","arguments":{"file":"sensor.csv"}}}\n'
        p=subprocess.run([exe,*args],capture_output=True,input=data,timeout=20)
        assert p.returncode==0 and not p.stderr,(args,p.returncode,p.stderr[:100])
        if "session" in args:
            rows=[json.loads(line) for line in p.stdout.splitlines()]
            assert len(rows)==3 and "42" in str(rows[1]["result"]["value"]) and rows[2]["cleared"]
        elif "mcp" in args:assert not json.loads(p.stdout)["result"]["isError"]
        else:
            assert p.stdout.strip()==b'I64(42)'
            args[args.index("10000")]="100"
            q=subprocess.run([exe,*args],capture_output=True,input=b'',timeout=20)
            assert q.returncode==2 and not q.stdout and b'work budget' in q.stderr
        seen[hashlib.sha256(block.encode()).hexdigest()]=p.returncode
assert len(seen)==3
print(json.dumps(dict(binary=hashlib.sha256(exe.read_bytes()).hexdigest(),blocks=seen),indent=2))

"""Test the native broker with finite, synthetic requests and a fresh directory."""
from pathlib import Path
import hashlib,json,os,subprocess,sys,tempfile
exe=Path(sys.argv[1]).resolve()
surface=json.loads(Path(sys.argv[2]).read_text())["help"]
if not __debug__ or len(set(surface))!=99: raise ValueError("99 command inventory required")
def job(options,args,payload=b""):
    p=subprocess.run([exe,"--isolate",*options,"--",*args],input=payload,capture_output=True,timeout=55)
    assert b"DO_NOT_EXPORT" not in p.stdout+p.stderr
    return p
denied={}
with tempfile.TemporaryDirectory() as d:
    os.chdir(d)
    Path("secret.csv").write_text("sessionId=DO_NOT_EXPORT")
    Path("large.csv").write_bytes(b"X"*1500001)
    Path("data.csv").write_text("1,2,3")
    Path("unselected.jm").write_text("252+123")
    Path("alias.csv").symlink_to("data.csv")
    Path("pair.csv").write_text("1")
    os.link("pair.csv","other.csv")
    for name in surface:
        cmd=name.split()
        for label,options,extra in [
            ("argument bytes",[],["x"*65536]),
            ("argument count",[],["1"]*1024),
            ("file bytes",["--input","large.csv"],[]),
            ("credential input",["--input","secret.csv"],[]),
            ("credential argument",[],["clientSecret=DO_NOT_EXPORT"]),
            ("link",["--input","alias.csv"],[]),
            ("multiple links",["--input","pair.csv"],[]),
            ("duplicate",["--input","data.csv"]*2,[]),
            ("path",["--input","../data.csv"],[])]:
            p=job(options,cmd+extra)
            if p.returncode!=2 or p.stdout or not p.stderr.startswith(b"error: "):
                raise ValueError((label,name,p.returncode))
            denied[label]=denied.get(label,0)+1
        p=job([],cmd+["--help"])
        if p.returncode or b'Usage:' not in p.stdout: raise ValueError(("help",name,p.stderr[:85]))
    for cmd in [[],["session"],["mcp"]]:
        p=job([],cmd,b"x"*1500001)
        assert p.returncode==2 and b"stdin budget" in p.stderr
    for path in ["unselected.jm",str(Path("unselected.jm").resolve())]:
        p=job([],["run",path])
        assert p.returncode==2 and b"375" not in p.stdout
    assert job(["--input","unselected.jm"],["run","unselected.jm"]).stdout.strip()==b"375"
    assert job([],["run","unselected.jm"]).returncode==2
    assert job([],["eval","6*7"]).stdout.strip()==b"I64(42)"
    req=b'{"id":1,"method":"tools/call","params":{"name":"stats","arguments":{"file":"data.csv"}}}\n'
    p=job(["--input","data.csv"],["mcp","--read","data.csv","--allow-tool","stats"],req)
    assert not json.loads(p.stdout)["result"]["isError"]
    assert job([],["mcp","--read","data.csv","--allow-tool","stats"],req).returncode==2
print(json.dumps(dict(binary=hashlib.sha256(exe.read_bytes()).hexdigest(),denied=denied,
    help=len(surface),stdin=3,project_isolation=True,mcp_grants=True),indent=2))

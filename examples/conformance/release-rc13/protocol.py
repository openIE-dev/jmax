"""Real, lockstep exchanges with private workspaces, using only synthetic inputs."""
from pathlib import Path
import hashlib,json,os,subprocess,sys,tempfile,select
exe=Path(sys.argv[1]).resolve()
if not __debug__ or subprocess.check_output([exe,"--version"]).strip()!=b'jmax 0.1.34-rc.13':
    raise ValueError("enable assertions and use rc.13")
def invoke(*args, data=b''):
    return subprocess.run([exe,*args],input=data,capture_output=True,timeout=30)
def open_stream(*args):
    return subprocess.Popen([exe,"--isolate","--stream",*args],stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE,stderr=subprocess.PIPE,bufsize=0)
def exchange(child, obj):
    child.stdin.write(json.dumps(obj).encode()+b'\n')
    assert select.select([child.stdout],[],[],15)[0],"no response before EOF"
    data=child.stdout.readline()
    assert data and b'DO_NOT_PRINT' not in data, data[:80]
    return json.loads(data)
def close(child):
    child.stdin.close()
    assert child.wait(timeout=15)==0,child.stderr.read()[:200]
    assert not child.stdout.read()
names=json.loads(Path(sys.argv[2]).read_text())["help"]
assert len(set(names))==99
with tempfile.TemporaryDirectory() as work:
    os.chdir(work)
    for name in names:
        result=invoke(name,*(["0"]*4096))
        assert result.returncode==2 and not result.stdout and b'command input budget' in result.stderr,name
    cases=[["heat","--nx","18446744073709551615"],["heat3d","--nx","10000","--ny","10000"],
           ["topopt","--iters","2000000"],["lbm","--nx","600","--ny","600","--steps","5000"],
           ["sde","y","y","--dt","1e-17"],["stokes","--n","1000000"],
           ["fno","--n","10000000"],["bench","--max-n","1000000"]]
    for args in cases:
        res=invoke(*args)
        assert res.returncode==2 and b'solver budget exceeded' in res.stderr,(args,res.stderr[:130])
    repl=invoke(data=b'x'*1500001+b'\n6*7\nexit\n')
    assert repl.returncode==0 and b'too large' in repl.stderr and b'42' in repl.stdout
    a,b=[open_stream("--","session","--json") for _ in range(2)]
    try:
        for child,value in ((a,41),(b,52)):
            assert exchange(child,dict(op="append",source="let marker = "+str(value)))["ok"]
        for child,value in ((a,41),(b,52)):
            out=exchange(child,dict(op="append",source="marker + 1"))
            assert out["ok"] and str(value+1) in str(out["result"]["value"]),out
            assert not exchange(child,dict(op="append",source="("*36+"1"+")"*36))["ok"]
            assert exchange(child,dict(op="append",source="marker"))["ok"]
            assert exchange(child,dict(op="reset"))["cleared"]
            assert exchange(child,dict(op="source"))["source"]==""
            close(child)
    finally:
        for child in (a,b):
            if child.poll() is None:child.kill();child.wait()
    Path("sensor.csv").write_text("1,2,3")
    m=open_stream("--input","sensor.csv","--","mcp","--allow-tool","stats","--read","sensor.csv")
    try:
        assert [t["name"] for t in exchange(m,dict(id=1,method="tools/list"))["result"]["tools"]]==["stats"]
        for i,file in enumerate(["other.csv","sensor.csv"]):
            out=exchange(m,dict(id=2+i,method="tools/call",params=dict(name="stats",arguments=dict(file=file))))
            assert out["result"]["isError"]==(i==0),out
        for i in range(100):
            assert exchange(m,dict(id=4+i,method="ping"))["id"]==4+i
        close(m)
    finally:
        if m.poll() is None:m.kill();m.wait()
    for bad in [b'{"source":"sessionId\\u003dDO_NOT_PRINT"}\n',b'a'*1500001]:
        res=invoke("--isolate","--stream","--","session","--json",data=bad)
        assert res.returncode==2 and not res.stdout and b'DO_NOT_PRINT' not in res.stderr
print(json.dumps(dict(binary=hashlib.sha256(exe.read_bytes()).hexdigest(),argv=len(names),
    shapes=len(cases),independent_sessions=2,recovered=True,denied_streams=2,mcp_pings=100)))

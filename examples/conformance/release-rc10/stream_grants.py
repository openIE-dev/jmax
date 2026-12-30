"""Replay the complete grant matrix in isolated MCP streams with no user files."""
from pathlib import Path
import sys, tempfile, subprocess, json, hashlib
binary=Path(sys.argv[1]).resolve()
if not __debug__:raise ValueError("assertions required")
def invoke(grants, requests):
    data=b"".join(json.dumps(dict(jsonrpc="2.0",id=i,method=method,params=params)).encode()+b"\n"
                  for i,(method,params) in enumerate(requests))
    res=subprocess.run([binary,"--isolate","--stream","--","mcp",*grants],input=data,cwd=work,
                       capture_output=True,timeout=45,env={"PATH":"","HOME":work,"TMPDIR":work})
    assert res.returncode==0 and not res.stderr, res.stderr[:80]
    replies=[json.loads(s) for s in res.stdout.splitlines()]
    assert [r["id"] for r in replies]==list(range(len(requests)))
    return [r["result"] for r in replies]
listing=("tools/list",{})
with tempfile.TemporaryDirectory() as work:
    all_names=sorted(t["name"] for t in invoke([], [listing])[0]["tools"])
    assert len(set(all_names))==len(all_names)==92
    for allowed in all_names:
        requests=[("tools/call",dict(name=name,arguments={})) for name in all_names if name!=allowed]
        invalid=("tools/call",dict(name=allowed,arguments={"unexpected_parameter":1}))
        rows=invoke(["--allow-tool",allowed],[listing,*requests,invalid,("ping",{})])
        assert [t["name"] for t in rows[0]["tools"]]==[allowed]
        assert all(x["isError"] and x["content"][0]["text"]=="tool not available" for x in rows[1:-2])
        assert rows[-2]["isError"] and rows[-2]["content"][0]["text"]=="unknown argument"
        assert rows[-1]=={}
    assert not list(Path(work).iterdir())
print(json.dumps(dict(binary=hashlib.sha256(binary.read_bytes()).hexdigest(),tools=len(all_names),
      denied=len(all_names)*(len(all_names)-1),invalid=len(all_names),recovered=len(all_names))))

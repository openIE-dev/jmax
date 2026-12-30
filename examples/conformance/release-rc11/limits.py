"""Check solver preflight and synthetic secret filtering against an actual next-profile binary."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

exe = Path(sys.argv[1]).resolve()


def require(ok, msg):
    if not ok:
        raise RuntimeError(msg)


def run(*args, data="", code=0):
    p = subprocess.run([exe, *args], input=data, text=True, cwd=work,
                       env={"PATH": "", "HOME": str(work), "TMPDIR": str(work)},
                       capture_output=True, timeout=20)
    require(p.returncode == code and "DO_NOT_PRINT" not in p.stderr+p.stdout, args)
    return p


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp)
    (work/"large").write_text("999999 999999 1\n")
    (work/"direct").write_text("1000 1000 1\n")
    (work/"rhs").write_text("1\n"*1001)
    (work/"wide").write_text("1 "*65536+"\n")
    for args in (["lowrank","wide","--rank","1"], ["lusolve","direct","rhs","--triplets"],
                 ["eigs","large","--triplets"], ["eigs","large","--triplets","--sigma","1"]):
        p = run(*args, code=2)
        require(not p.stdout and "solver budget exceeded" in p.stderr, args)
    require("42" in run("eval","6*7").stdout, "recovery")
    print("PASS four solver preflights and fresh evaluation")

    def request(i, method, **params):
        return json.dumps(dict(jsonrpc="2.0",id=i,method=method,params=params))+"\n"

    tools = json.loads(run("mcp", data=request(1,"tools/list")).stdout)["result"]["tools"]
    keys = ["accessToken","refresh-token","session_id","privateKey","clientSecret"]
    require(len(tools)==92, "catalog")
    for tool in tools:
        name = tool["name"]
        wire = "".join(request(i,"tools/call",name=name,arguments={key:"DO_NOT_PRINT"})
                       for i,key in enumerate(keys))
        wire += request(len(keys),"ping")
        p = run("mcp","--allow-tool",name,data=wire)
        rows = [json.loads(s) for s in p.stdout.splitlines()]
        require([row["id"] for row in rows]==list(range(len(keys)+1)) and rows[-1]["result"]=={},name)
        for row in rows[:-1]:
            result = row["result"]
            require(result["isError"] and result["content"][0]["text"]=="sensitive content withheld",name)
    print("PASS",len(tools)*len(keys),"synthetic markers withheld and 92 session recovery checks")

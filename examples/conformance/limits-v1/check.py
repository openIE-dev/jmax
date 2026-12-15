"""Exercise stdio framing, error handling and recovery with the actual JMax CLI."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

def message(method,identifier=None,**params):
    row=dict(jsonrpc="2.0",method=method,params=params)
    if identifier is not None:
        row["id"]=identifier
    return json.dumps(row,separators=(",",":")).encode()

def require(ok,context):
    if not ok:
        raise ValueError(context)

def run(exe):
    limit=1024*1024
    ping=message("ping","exact").ljust(limit)
    requests=[
        message("notifications/initialized"),
        message("ping"),
        message("tools/call",name="eval",arguments={"expr":"1+1"}),
        ping,
        ping+message("ping","suffix"),
        b"\xff",
        message("tools/call","rejected",name="eval",arguments={"expr":"corr([1,2],[3,3])"}),
        message("tools/call","good",name="eval",arguments={"expr":"polyval([2,3,4],5)"}),
        message("tools/list","catalog"),
        message("ping","last"),
    ]
    with tempfile.TemporaryDirectory() as wd:
        out=subprocess.run([exe,"mcp"],input=b"\n".join(requests),capture_output=True,cwd=wd,timeout=30)
    require(out.returncode==0 and not out.stderr,"unexpected server exit or diagnostics")
    replies=[json.loads(line) for line in out.stdout.splitlines()]
    require([row["id"] for row in replies]==["exact",None,None,"rejected","good","catalog","last"],"reply ids")
    require(all(row["jsonrpc"]=="2.0" for row in replies),"protocol")
    require(replies[0]["result"]==replies[6]["result"]=={},"ping")
    require(replies[1]["error"]==dict(code=-32001,message="request byte limit exceeded"),"byte limit")
    require(replies[2]["error"]["code"]==-32700,"utf8")
    require(replies[3]["result"]["isError"] is True,"invalid sample")
    valid=replies[4]["result"]
    require(valid["isError"] is False and float(valid["content"][0]["text"])==117,"recovery")
    tools=replies[5]["result"]["tools"]
    require(len(tools)==len({tool["name"] for tool in tools})==92,"tool catalog")
    return dict(executable=hashlib.sha256(exe.read_bytes()).hexdigest(),
                records=len(requests),replies=len(replies),tools=len(tools),
                accepted_bytes=len(ping),oversize_error=-32001,utf8_error=-32700,
                rejected_constant=True,polynomial_result=117,final_ping=True)

if __name__=="__main__":
    print(json.dumps(run(Path(sys.argv[1]).resolve()),sort_keys=True,indent=2))

"""Replay session framing and file limit checks against a native executable."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json, subprocess, sys
exe=Path(sys.argv[1]).resolve()
def run(args, data=b""):
    p=subprocess.run([exe,*args],input=data,capture_output=True,timeout=20)
    if p.returncode<0: raise RuntimeError(args)
    return p.stdout+p.stderr
def require(ok, detail):
    if not ok: raise ValueError(detail[:400])
valid=b'{"op":"append","source":"12"}\n'
ask=b'{"op":"source"}'
data=valid+b' '*9001025+ask+b'\n\xff\n'+ask+b'\r\n'
out=run(["session","--json"],data)
r=list(map(json.loads,out.splitlines()))
require(len(r)==4 and r[0]["ok"] and r[1]["error"]=="Session record too large." and
        r[2]["error"]=="Expected UTF-8." and r[3]["source"]=="12",out)
limit=1500000
for end in (b':end',b':cancel'):
    out=run(["session"],b":begin\n"+b" "*800000+b"\n"+b" "*800000+b"\nignored = 98765\n"+end+b"\n42\n:source\n")
    require(b"Discarding" in out and b"98765" not in out and b"42" in out,out)
out=run(["session"],b"1\n"+b" "*(limit+1)+b"ignored = 98765\n42\n:source\n")
require(b"too large" in out and b"98765" not in out and b"42" in out,out)
with TemporaryDirectory() as d:
    for cmd,cap,msg in [(["notebook"],10000000,b"10 MB"),(["touchstone"],1400000,b"1.4 MB"),(["emit","python"],limit,b"Source byte limit"),(["export"],limit,b"Source byte limit")]:
        f=Path(d)/"oversized.jm"
        f.write_bytes(b" "*(cap+1))
        out=run([*cmd,f])
        require(msg in out,out)
print("8 session and file boundary cases passed")

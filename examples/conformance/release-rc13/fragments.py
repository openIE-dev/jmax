"""Check cumulative stream limits and withholding before a second record is forwarded."""
import subprocess, tempfile, json, hashlib, sys, select
from pathlib import Path
exe=Path(sys.argv[1]).resolve()
if not __debug__ or subprocess.check_output([exe,"--version"]).strip()!=b"jmax 0.1.34-rc.13":
    raise ValueError("use rc.13 with assertions enabled")
results={}
with tempfile.TemporaryDirectory() as work:
    Path(work,"site.csv").write_bytes(b"1,2,3")
    for args,record in ((["session","--json"],b'{"op":"append","source":"6*7"}\n'),
                        (["mcp"],b'{"id":1,"method":"ping"}\n')):
        for mode in ("short","marker","exact"):
            second=record if mode!="marker" else b'{"source":"sessionId\\u003dEXAMPLE_ONLY"}\n'
            limit=5+len(record)+len(second)-(mode=="short")
            cmd=[exe,"--isolate","--stream","--input","site.csv","--input-bytes",str(limit),"--",*args]
            with subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                                  cwd=work,bufsize=0) as child:
                try:
                    child.stdin.write(record)
                    assert select.select([child.stdout],[],[],15)[0]
                    first=json.loads(child.stdout.readline())
                    assert first.get("ok") if args[0]=="session" else first.get("id")==1
                    for b in second[:-1]:child.stdin.write(bytes([b]))
                    assert not select.select([child.stdout],[],[],0.05)[0]
                    out,err=child.communicate(second[-1:],timeout=15)
                    assert b"EXAMPLE_ONLY" not in out+err
                    if mode=="exact":
                        reply=json.loads(out)
                        assert reply.get("ok") if args[0]=="session" else reply.get("id")==1
                        assert child.returncode==0
                    else:
                        assert not out and child.returncode==2
                        if mode=="short":assert b"stream input budget exceeded" in err
                    results[args[0]+"-"+mode]=child.returncode
                finally:
                    if child.poll() is None:child.kill();child.wait()
print(json.dumps(dict(binary=hashlib.sha256(exe.read_bytes()).hexdigest(),cases=results)))

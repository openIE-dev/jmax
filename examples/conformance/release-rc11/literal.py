"""Replay the selected literal CLI examples with the current CPU build. No shell."""
from pathlib import Path
import re,json,shutil,subprocess,tempfile,hashlib,shlex,sys
if not __debug__: raise ValueError("assertions required")
exe=Path(sys.argv[1]).resolve()
examples=Path("examples")
files={"exchange":["readings.json"],"datasets":["receiver.json"],"streaming":["power.csv","power.schema.json"],
       "neural":["input-719.json"],"seasonal":["window.json"],"inference":["paired.json"],
       "precision":[],"models":["deployment.json"]}
results=[]
for path in sorted(examples.glob("*/README.md")):
    name=path.parent.name.split("_")[0]
    if name not in files:continue
    blocks=re.findall(r"(?ms)^```sh\n(.+?)^```",path.read_text())
    with tempfile.TemporaryDirectory() as d:
        work=Path(d)
        for f in files[name]:
            shutil.copyfile(path.parent/f,work/f)
        for block in blocks:
            for line in block.splitlines():
                if not line.startswith("jmax ") or "--backend gpu" in line:continue
                _,*args=shlex.split(line)
                assert args[0] in {"eval","forecast","dataset","query","transcode","infer","network","run"},line
                dest=None
                if len(args)>2 and args[-2]==">":
                    assert args[-1] in ("results.json","report.html")
                    dest=work/args[-1]
                    args=args[:-2]
                p=subprocess.run([exe,*args],cwd=d,capture_output=True,timeout=40)
                assert p.returncode==0 and b"error:" not in p.stderr.lower(),(path,line,p.stderr[:200])
                if dest:dest.write_bytes(p.stdout)
                if args[0]=="eval": assert json.loads(p.stdout)
                if args[0]=="infer":
                    if "--html" in args:assert b"<html" in p.stdout.lower()
                    else:assert json.loads(p.stdout)
                for flag in ("--out","--plot"):
                    if flag in args: assert (work/args[args.index(flag)+1]).stat().st_size>0
                if args[0] in ("query","transcode","dataset") and len(args)>2:
                    assert (work/args[2]).stat().st_size>0
                results.append(dict(path=str(path),command=line,exit=p.returncode,
                                    sha256=hashlib.sha256(p.stdout).hexdigest()))
        if name=="exchange":
            assert json.loads((work/"readings.json").read_text())==json.loads((work/"recovered.json").read_text())
        if name=="streaming":assert json.loads((work/"sample.json").read_text())
        if name=="seasonal":assert "<svg" in (work/"power.svg").read_text()
        if name=="neural":assert json.loads((work/"cpu.json").read_text())["execution"]["backend"]=="cpu"
print(json.dumps(dict(binary=hashlib.sha256(exe.read_bytes()).hexdigest(),commands=results),indent=2))

"""Time matched native command invocations and reject numerical changes."""
from hashlib import sha256
import json
from pathlib import Path
import platform
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

if not __debug__:
    raise SystemExit("Assertions are required.")
previous,current,book = map(lambda s: Path(s).resolve(),sys.argv[1:])
print(platform.system(),platform.machine())
if Path('/proc/cpuinfo').exists():
    print(next((x.split(':',1)[1].strip() for x in Path('/proc/cpuinfo').read_text().splitlines()
                if x.startswith("model name")),"Unknown CPU"))
for label,p in zip(("Previous","Current","Study"),(previous,current,book)):
    print(label,"SHA256",sha256(p.read_bytes()).hexdigest())
for p in previous,current:
    print(subprocess.check_output([p,"--version"],text=True).strip())

def invoke(binary,src):
    return subprocess.run([binary,"run",src],text=True,capture_output=True,timeout=60)

with TemporaryDirectory() as tmp:
    src = Path(tmp)/"use.jm"
    prefix = "fn triangular(count: int) -> float:\n  sum(k for k in 1..=count)\nfn main():\n  "
    src.write_text(prefix+"let result = triangular(700000)\n  [result,result,result]\n")
    before,after = (invoke(b,src) for b in (previous,current))
    assert before.returncode==0 and json.loads(before.stdout)==[245000350000]*3
    assert after.returncode==0 and json.loads(after.stdout)==[245000350000]*3
    src.write_text(prefix+"let a = triangular(1000001)\n  let b = triangular(1000001)\n  a+b\n")
    for p in previous,current:
        fail = invoke(p,src)
        assert fail.returncode!=0 and "Iteration budget exceeded" in fail.stderr
    print("PASS saved calls recovered and independent calls still bounded")

timings = [[],[]]
reference = None
for pair in ((0,1),(1,0),(0,1)):
    for idx in pair:
        binary = (previous,current)[idx]
        start = perf_counter()
        result = subprocess.check_output([binary,"notebook",book,"--json","--fresh"],timeout=180)
        seconds = perf_counter()-start
        data = [json.loads(s) for s in result.splitlines()]
        assert len(data)==len([c for c in json.loads(book.read_text())["cells"] if c["type"]=="code"]) and all(row["ok"] for row in data)
        if reference is None:
            reference = data
        assert data==reference, "Notebook output changed"
        timings[idx].append(seconds)
        print("Time",idx,f"{seconds:.6f}")
a,b = map(median,timings)
print("PASS six identical notebook replays")
print(f"Median seconds from 3 processes per build {a:.6f} {b:.6f}")
print(f"Time ratio {a/b:.3f}")

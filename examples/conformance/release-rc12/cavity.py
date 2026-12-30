"""Independent single-worker qualification of the published cavity problem."""
from pathlib import Path
import hashlib, json, os, subprocess, sys, tempfile, time
from xml.etree import ElementTree
exe=Path(sys.argv[1]).resolve()
if not __debug__ or subprocess.check_output([exe,"--version"]).strip()!=b"jmax 0.1.34-rc.12":
    raise ValueError("enable assertions and use rc.12")
with tempfile.TemporaryDirectory() as work:
    args=["stokes","--n","48","--reynolds","200","--out","cavity-re200.svg"]
    start=time.monotonic()
    p=subprocess.run([exe,*args],env=dict(PATH=work,HOME=work,TMPDIR=work,NO_COLOR="1",RAYON_NUM_THREADS="1"),
                     cwd=work,capture_output=True,text=True,check=True,timeout=120)
    elapsed=time.monotonic()-start
    assert "Picard 18 iters (converged)" in p.stdout+p.stderr
    svg=ElementTree.parse(Path(work,args[-1])).getroot()
    assert svg.tag.endswith("svg") and len(list(svg.iter()))>3
    print(json.dumps(dict(binary=hashlib.sha256(exe.read_bytes()).hexdigest(),args=args,seconds=elapsed,
                          workers=1,iterations=18,converged=True,svg=True)))

"""Rebuild the proof and compare every vertex with a separate exact model."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import json
import math
import subprocess
import sys

def run(*args):
    return subprocess.check_output(args, text=True, timeout=90).strip()

def require(ok, value):
    if not ok:
        raise ValueError(value)

def study(jmax, certify, lean):
    book = Path(__file__).with_name("window.jmnb").resolve()
    expanded = run(jmax, "eval", "expand((v*i+p)*t)")
    require(expanded == "i*t*v + p*t", expanded)
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)/"certificate"
        run(certify, "issue", jmax, lean, book, folder)
        proof = json.loads(run(certify, "verify", jmax, lean, book, folder))
        require(proof["book"] == hashlib.sha256(book.read_bytes()).hexdigest(), proof["book"])
        reserve = next(c for c in proof["cells"] if c["name"] == "reserve")
        # Raise the maximum by one tick. The non-negative bound must now fail.
        bad = Path(tmp)/"unsafe.jmnb"
        bad.write_text(book.read_text().replace("28.9", "29.0"))
        rejected = subprocess.run([certify, "issue", jmax, lean, bad, Path(tmp)/"unsafe"],
                                  capture_output=True, text=True, timeout=90)
        require(rejected.returncode > 0 and "Claim excludes part of [26049/1000, 9019/250]" in rejected.stderr, rejected)
    vertices = []
    for v,i,p,t,b in product(("4.8","5.2"),("0.18","0.22"),("0.05","0.1"),("28.5","28.9"),("36.0","39.0")):
        expected = Q(b)-Q(i)*Q(t)*Q(v)-Q(p)*Q(t)
        observed = float(run(jmax, "eval", f"{b} - ({v} * {i} + {p}) * {t}").removeprefix("F64(").removesuffix(")"))
        require(math.isclose(observed,float(expected),abs_tol=1e-10,rel_tol=0), (expected,observed))
        vertices.append(dict(inputs=[v,i,p,t,b], exact=str(expected), observed=observed))
    values = [Q(v["exact"]) for v in vertices]
    require([min(values),max(values)] == list(map(Q,reserve["interval"])),reserve["interval"])
    max_watts = Q("5.2")*Q("0.22")+Q("0.1")
    limit = 36/max_watts
    require(min(values)>0 and Q("28.9") < limit < 29,limit)
    return dict(derivation=expanded, limit_seconds=str(limit), minimum_joules=str(min(values)),
                next_tick_joules=str(36-29*max_watts), unsafe_rejected=True, vertices=vertices,
                version=run(jmax,"--version"), lean=run(lean,"--version"), certificate=proof)

if __name__ == "__main__":
    print(json.dumps(study(*(Path(x).resolve() for x in sys.argv[1:])), indent=2, allow_nan=False))

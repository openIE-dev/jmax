"""Check the published radio study, its analytic control and both Lean replays."""
from fractions import Fraction as Q
from itertools import product
import math

ID = "window-v1"

def check(base, load, digest):
    def require(ok):
        if not ok:
            raise ValueError("Invalid radio study")
    folder = base/"evidence"/ID
    guide = base.parent/"examples"/"conformance"/ID
    manifest = load(folder/"manifest.json")
    require(manifest["tested"] == "2026-12-29")
    require(set(manifest["sources"]) == {"README.md","window.jmnb","replay.py"})
    for name, sha in manifest["sources"].items():
        require(digest(guide/name) == sha)
    prior = None
    for host, arch in [("mac","arm64-apple"),("linux","x86_64-unknown-linux")]:
        path = folder/(host+".json")
        require(digest(path) == manifest[host])
        data = load(path)
        require(data["version"] == "jmax 0.1.34-rc.2" and arch in data["lean"] and "4.36.0" in data["lean"])
        require(data["derivation"] == "i*t*v + p*t" and data["unsafe_rejected"] is True)
        require(data["limit_seconds"] == "9000/311" and data["next_tick_joules"] == "-19/250")
        proof = data["certificate"]
        require(proof["book"] == manifest["sources"]["window.jmnb"] and proof["status"] == "verified")
        require(proof["theorems"] == 16 and len(proof["cells"]) == 9)
        require(prior is None or prior == proof)
        prior = proof
        bounds = [("4.8","5.2"),("0.18","0.22"),("0.05","0.1"),("28.5","28.9"),("36.0","39.0")]
        remaining = set(product(*bounds))
        values = []
        for row in data["vertices"]:
            point = tuple(row["inputs"])
            require(point in remaining)
            remaining.remove(point)
            v,i,p,t,b = map(Q,point)
            reserve = b-(v*i+p)*t
            require(Q(row["exact"]) == reserve and math.isclose(row["observed"], float(reserve), rel_tol=0, abs_tol=1e-10))
            values.append(reserve)
        require(not remaining and min(values) == Q(data["minimum_joules"]) == Q(121,2500))
        require(proof["cells"][-1]["name"] == "reserve")
        require(list(map(Q,proof["cells"][-1]["interval"])) == [min(values),max(values)])
    return manifest

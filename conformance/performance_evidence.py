"""Recompute interactive timings and reject incomplete or altered performance claims."""
from pathlib import Path
import json
import subprocess
import sys

ID = "performance-0.1.33"
SOURCE = Path(__file__).resolve().parents[1] / "examples/conformance/performance"
MANIFEST = "e12566f0de6838451f987335aef341f09e6d44a9132171b9c4f525d8843a7234"
LABELS = {"manifest.json":"Protocol manifest", "raw.json":"Raw samples",
          "report.json":"Timing and memory", "challenge.json":"Rejection checks"}


def require(ok, reason):
    if not ok:
        raise ValueError("Invalid performance evidence for " + reason)


def check(base, load, digest):
    folder = base / "evidence" / ID
    manifest = folder / "manifest.json"
    require(manifest.is_file() and digest(manifest)==MANIFEST,"manifest")
    data = load(manifest)
    require(data["criteria"]==["T05"] and data["protocol"]=="5affd747f2515c8d05f41d96445575f8dc6ed32f","protocol")
    require(set(data["evidence"])==LABELS.keys()-{"manifest.json"},"records")
    for root,group in [(SOURCE,"source"),(folder,"evidence")]:
        for name,checksum in data[group].items():
            require((root/name).is_file() and digest(root/name)==checksum,name)
    raw = load(folder/"raw.json")
    machine = raw["machine"]
    require(machine["binaries"]["baseline"]=="13eb858dc6a34f27abf9d83f3e567347329156d7b1f7fe1ae00b4113301309db"
            and machine["binaries"]["candidate"]=="ada240ef90d914d466034fdb2f30aa14dbb2f95dcc9ae4b454170566dcd709b6","releases")
    require(machine["versions"]["baseline"]=="jmax 0.1.32" and machine["versions"]["candidate"]=="jmax 0.1.33","versions")
    require(machine["governor"]=="performance" and "395" in machine["model"],"CPU")
    run = subprocess.run([sys.executable,"-B",SOURCE/"gate.py",folder/"raw.json"],
                         capture_output=True,text=True,timeout=20)
    report = load(folder/"report.json")
    require(run.returncode==0 and json.loads(run.stdout)==report,"budget replay")
    require(report["passed"] and report["blocks"]==220 and report["replies"]==5500,"coverage")
    challenge = load(folder/"challenge.json")
    require(challenge["unmodified"]["exit"]==0 and challenge["slow_delivery"]["exit"]==1
            and ["delivery","warm_ns"] in challenge["slow_delivery"]["regressions"],"rejection")
    for key in ["missing_octave","incorrect_result"]:
        require(challenge[key]["exit"]!=0 and challenge[key]["error"],key)
    return data

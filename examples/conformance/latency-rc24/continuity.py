"""Fail closed on missing, repeated or substituted rc.24 windows."""
from pathlib import Path
import json
import math
import re

ROOT = Path(__file__).resolve().parents[3] / "conformance/evidence"
ARM = "bf69a30369b0a3e48941a75b6e12f4fe9d526c1b5bc34ce6b1c3f3b8580be534"
X86 = "b619d411b2e327363b935af25c8e1bb3feb81766519d52f3b5e7d9bf0a0aba17"


def require(truth, reason):
    if not truth:
        raise ValueError(reason)


def close(x, y):
    if isinstance(x, list) and isinstance(y, list):
        return len(x) == len(y) and all(close(a,b) for a,b in zip(x,y))
    return (type(x) in (int,float) and type(y) in (int,float)
            and math.isfinite(x) and math.isfinite(y)
            and math.isclose(x,y,rel_tol=1e-10,abs_tol=1e-10))


def runtime(arm, x86, symbolic, expected, browser):
    require((arm["machine"],x86["machine"]) == ("aarch64","x86_64"), "platform")
    for data, sha in ((arm,ARM),(x86,X86)):
        require(data["binary"]==sha and data["system"]=="Linux" and
                data["version"]=="0.1.34-rc.24", "build identity")
    require(len(arm["answers"])==124 and arm["answers"]==x86["answers"]
            and all(v["ok"] is True for v in arm["answers"].values()),"native discrepancy")
    require(symbolic["binary"]==ARM and expected["binary"]==X86 and
            symbolic["results"]==expected["results"] and len(symbolic["results"])==38
            and len(symbolic["rejected"])==12 and symbolic["corruptions"]==9,
            "symbolic results")
    require(browser["native"]==X86 and bool(browser["browser"]), "browser version")
    pairs={(w,t) for w in (390,1280) for t in ("notebook","studio")}
    for row in browser["runs"]:
        key=row["width"],row["tool"]
        require(key in pairs, "browser coverage")
        pairs.remove(key)
        studio = key[1]=="studio"
        require(re.fullmatch("/"+key[1]+r"-kernel\.[a-f0-9]+\.js",row["path"]), "kernel path")
        require(row["limit"]==(1_500_000 if studio else 10_000_000)
                and row["sweep"]==(8 if studio else None) and row["refusals"]==2
                and row["fresh"] is True and row["checks"]==[
                    "Sensitive content withheld. Remove credentials before importing or running a study.",
                    "Input exceeds the worker budget."], "worker boundaries")
        require(row["unsupported"]==[] and row["records"].keys()==arm["answers"].keys()
                and all(close(v["value"],row["records"][name])
                        for name,v in arm["answers"].items()), "browser numerical discrepancy")
    require(not pairs, "missing browser runs")


def verify(root=ROOT):
    base=root/"latency-rc24"
    def read(p):
        return json.loads(p.read_bytes())
    prior=root/"stream-rc23/status24"
    runtime(read(base/"arm64/native-report.json"),read(prior/"native-report.json"),
            read(base/"arm64/integrals.json"),read(prior/"integrals.json"),
            read(base/"worker-results.json"))


if __name__=="__main__":
    verify()
    print("PASS two native builds, 38 symbolic results and four live sets of 124 browser answers")

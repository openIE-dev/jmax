"""Verify the pinned migration suite and execution receipts."""
from pathlib import Path
import re

ID = "migrate-0.1.0"
SOURCE = Path(__file__).resolve().parents[1] / "examples/conformance/development/migration"
MANIFEST = "516b1ed410da4bb8cc343ea7b213dbd56563b318809e6ec6e891d0024d887849"
LABELS = {"manifest.json":"Migration inputs", "references.json":"Reference results",
          "linux.json":"Linux replay", "mac.json":"Apple silicon replay"}

def require(ok, reason):
    if not ok:
        raise ValueError("Invalid migration evidence for " + reason)

def check(base,load,digest):
    folder=base/"evidence"/ID
    manifest=folder/"manifest.json"
    require(manifest.is_file() and digest(manifest)==MANIFEST,"manifest")
    data=load(manifest)
    require(data["criteria"]==["S05"],"scope")
    require(set(data["evidence"])==LABELS.keys()-{"manifest.json"},"artifacts")
    for root,group in [(SOURCE,"example"),(folder,"evidence")]:
        for name,checksum in data[group].items():
            require((root/name).is_file() and digest(root/name)==checksum,name)
    refs=load(folder/"references.json")
    require(refs==load(SOURCE/"refs.json") and len(refs["results"])==9,"controls")
    for name,os,arch in [("linux","Linux","x86_64"),("mac","Darwin","arm64")]:
        run=load(folder/(name+".json"))
        require((run["os"],run["machine"],run["runtime"])==(os,arch,"jmax 0.1.33"),name)
        require(all(re.fullmatch("[a-f0-9]{64}",run[k+"_sha256"]) for k in ("jmax","tool")),"executables")
        require(run["tolerance"]==1e-11 and len(run["accepted"])==11 and len(run["rejected"])==5,"counts")
        for lang in ("octave","matlab","r","julia","wolfram"):
            cases=[v for k,v in run["accepted"].items() if k.startswith(lang+"/")]
            require(len(cases)>=2 and all(v["target"]["artifact"] and v["stdout"] for v in cases),lang)
            require(all(v["target"]["command"]==("lm" if lang=="r" else "run") for v in cases),lang)
            errors=[v for v in run["rejected"].values() if v["dialect"]==lang]
            require(len(errors)==1 and "target" not in errors[0] and errors[0]["unsupported"],lang)
            for e in errors[0]["unsupported"]:
                require(e["line"]>0 and e["byte_column"]>0 and e["reason"],"diagnosis")
        for key,ref in refs["results"].items():
            require(run["accepted"][key]["reference"]==ref["runtime"],key)
        require(float(run["accepted"]["matlab/regime.m"]["stdout"])<0.99
                <=float(run["accepted"]["matlab/recover.m"]["stdout"]),"decision")
    return data

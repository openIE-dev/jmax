"""Evidence for the rc.2 build review and Studio recovery demonstration."""
from pathlib import Path
import re
import subprocess

ID = "recovery-rc2"
PIN = "2b10f085871000e9f2b95d9ce5af0a52519ca5ac783c5d2ab27f33e51cdf474e"
SOURCE = Path(__file__).resolve().parent.parent/"examples"/"conformance"

def check(base, load, digest):
    def require(ok, message):
        if not ok:
            raise ValueError("Recovery review: "+message)
    path=base/"evidence"/ID
    signed=path/"manifest.json"
    require(digest(signed)==PIN,"manifest")
    data=load(signed)
    for folder,group in [(path,"records"),(SOURCE,"sources")]:
        for name,sha in data[group].items():
            require(digest(folder/name)==sha,name)
    previous=base/"evidence/notebook-rc2"
    require(digest(path/"allowed_signers")==digest(previous/"allowed_signers"),"key")
    result=subprocess.run(["ssh-keygen","-Y","verify","-f",str(path/"allowed_signers"),
                           "-I","jmax-build","-n","jmax-build","-s",str(path/"manifest.json.sig")],
                          input=signed.read_bytes(),capture_output=True,timeout=10)
    require(result.returncode==0,"signature")
    build=load(previous/"manifest.json")
    require(digest(previous/"manifest.json")==data["build"],"source build")
    audit=load(path/"review.json")
    require(audit["packages"]==423 and audit["registry"]==382 and audit["local"]==41,"bill of materials")
    require(audit["inventory"]==build["materials"]["notebook/rc2/inventory.cdx.json"],"bill hash")
    require(audit["remaining"]==0 and len(set(audit["cleared"]))==7,"advisories")
    require(audit["rejected_licenses"]==audit["missing"]+audit["unrecognized"]==41
            and not audit["distribution_clearance"] and audit["maintenance"]==["chrono","paste"],"dispositions")
    from importlib.util import spec_from_file_location, module_from_spec
    spec=spec_from_file_location("critical_controls",SOURCE/ID/"regress.py")
    controls=module_from_spec(spec)
    spec.loader.exec_module(controls)
    for host,output in [("mac","macos-arm64"),("linux","linux-x86_64")]:
        log=(path/(host+".log")).read_text()
        totals=re.findall(r'^test result: ok\. (\d+) passed; 0 failed;',log,re.M)
        require("empty-release-target" in log and sum(map(int,totals))==248,"clean build "+host)
        for stage in ("released","clean"):
            replay=load(path/(host+"-"+stage+".json"))
            require(replay["version"]=="jmax 0.1.34-rc.2","version")
            if stage=="released":
                require(replay["executable"]==build["outputs"][output],"executable")
            else:
                require(replay["executable"]==data["clean"][host],"rebuild")
            controls.validate(replay["results"])
    browser=load(path/"browser.json")
    require(browser["hash"]==build["outputs"]["wasm32"],"WebAssembly")
    controls.validate(browser["results"])
    studio=load(path/"studio.json")
    require(studio["site"]=="https://charlot-lang.dev/studio/" and studio["candidate"]==studio["production"]
            and studio["snapshot"]!=studio["rollback"] and len(studio["production"])==3
            and "offline rollback and repaired primary PASS" in studio["production"][1],"live recovery")
    return data

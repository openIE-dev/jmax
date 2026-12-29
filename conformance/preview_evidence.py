"""Verify the native rc.3 review without changing the earlier records or acceptance count."""
import re
import subprocess

ID = "notebook-rc3"
PIN = "9cb68a558dba97a4fe774a0a5b8aa2492c1fdd97b956cb603d1f38d470446d96"

def check(base, load, digest):
    folder = base/"evidence"/ID
    def require(value, label):
        if not value:
            raise ValueError("Native preview evidence: " + label)
    path = folder/"manifest.json"
    require(digest(path)==PIN, "manifest")
    signed = load(path)
    key = folder/"allowed_signers"
    require(digest(key)==digest(folder.parent/"notebook-rc2"/key.name), "signer")
    for name, sha in signed["replays"].items():
        require(digest(folder/name)==sha, name)
    for doc in [path,folder/"SHA256SUMS"]:
        result = subprocess.run(["ssh-keygen","-Y","verify","-f",key,"-I","jmax-build",
                                "-n","jmax-build","-s",str(doc)+".sig"],
                                input=doc.read_bytes(),capture_output=True,timeout=10)
        require(result.returncode==0,doc.name)
    for line in (folder/"SHA256SUMS").read_text().splitlines():
        sha,name=line.split()
        require(signed["assets"][name]==sha,name)
    review = load(folder/"check.json")
    bill = load(folder/"inventory.json")["components"]
    require(review["sbom"]==digest(folder/"inventory.json") and len(bill)==423,"inventory")
    require(len(set(review["names"]))==41 and review["terms"]=="Apache-2.0 OR MIT","terms")
    for name in review["names"]:
        require([c["licenses"] for c in bill if c["name"]==name]==[[{"license":{"name":review["terms"]}}]],name)
    scan = load(folder/"deny-strict.log")["fields"]["licenses"]
    require(scan["errors"]==scan["warnings"]==0,"license findings")
    require(load(folder/"audit.json")["vulnerabilities"]["count"]==0,"advisories")
    for target in ("linux","mac"):
        d=folder/target
        api=load(d/"interfaces.json")
        require(len(api["commands"])==99 and len(api["tools"])==92,"interface count")
        log=(d/"build.txt").read_text()
        require(sum(map(int,re.findall(r"test result: ok. (\d+) passed",log)))==250,"test count")
        require(log.count(api["sha256"]+"  jmax")==2,"rebuild")
        cycle=load(d/"cycle.json")
        steps=cycle["steps"]
        require(cycle["rejected"]==5 and steps[:2]==steps[2:] and len(steps)==4,"rollback")
        require(steps[1]["sha256"]==api["sha256"] and steps[0]["version"]=="jmax 0.1.33","update")
        for report in ("limits","grants"):
            require(load(d/(report+".json"))["native"]==api["sha256"],report)

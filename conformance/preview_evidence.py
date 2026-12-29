"""Verify the native previews without changing the earlier records or acceptance count."""
import re
import subprocess

ID = "notebook-rc4"
PIN = "9cb68a558dba97a4fe774a0a5b8aa2492c1fdd97b956cb603d1f38d470446d96"

CURRENT = "9076e61f2fb0ba94154a9e2d31ba471e2abb9dd410c5ce2bbe5692de70257224"

def check(base, load, digest):
    _check(base, load, digest, "notebook-rc3", PIN, 423, 250)
    _check(base, load, digest, ID, CURRENT, 425, 361)

def _check(base, load, digest, release, pin, count, tests):
    folder = base/"evidence"/release
    def require(value, label):
        if not value:
            raise ValueError("Native preview evidence: " + label)
    path = folder/"manifest.json"
    require(digest(path)==pin, "manifest")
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
    require(review["sbom"]==digest(folder/"inventory.json") and len(bill)==count,"inventory")
    require(len(set(review["names"]))==41 and review["terms"]=="Apache-2.0 OR MIT","terms")
    for name in review["names"]:
        require([c["licenses"] for c in bill if c["name"]==name]==[[{"license":{"name":review["terms"]}}]],name)
    scan = load(folder/"deny-strict.log")["fields"]["licenses"]
    require(scan["errors"]==scan["warnings"]==0,"license findings")
    if release == ID:
        require(not {"chrono","paste"}.intersection(c["name"] for c in bill), "retired packages")
        for name, size in [("audit-locked",count),("audit-upstream",count),("legacy",268)]:
            audit = load(folder/(name+".json"))
            require(audit["lockfile"]["dependency-count"] == size and not audit["settings"]["ignore"]
                    and audit["vulnerabilities"]["count"] == 0 and not audit["warnings"], name)
    else:
        require(load(folder/"audit.json")["vulnerabilities"]["count"]==0,"advisories")
    for target in ("linux","mac"):
        d=folder/target
        api=load(d/"interfaces.json")
        require(len(api["commands"])==99 and len(api["tools"])==92,"interface count")
        if release == ID:
            previous=load(folder.parent/"notebook-rc3"/target/"interfaces.json")
            for key in ("commands","tools"):
                require(api[key]==previous[key],key)
            wide=load(d/"wide.json")
            require(wide["executable"]==api["sha256"] and wide["rank"]==1 and wide["sigma"]==256
                    and wide["columns"]==65536 and wide["rejections"]==4,"wide matrix")
            if target=="linux":
                require(wide["address_space_mib"]==512,"memory limit")
            guide=load(d/"manual.json")
            require(guide["native"]==api["sha256"] and len(guide["cases"])==141
                    and all(c["state"]=="pass" for c in guide["cases"]),"manual")
        log=(d/"build.txt").read_text()
        require(sum(map(int,re.findall(r"test result: ok. (\d+) passed",log)))==tests,"test count")
        require(log.count(api["sha256"]+"  jmax")==2,"rebuild")
        cycle=load(d/"cycle.json")
        steps=cycle["steps"]
        require(cycle["rejected"]==5 and steps[:2]==steps[2:] and len(steps)==4,"rollback")
        require(steps[1]["sha256"]==api["sha256"] and steps[0]["version"]=="jmax 0.1.33","update")
        for report in ("limits","grants"):
            require(load(d/(report+".json"))["native"]==api["sha256"],report)

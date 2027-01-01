"""Check signed reference exports, workflow receipts and shared Linux sessions."""
import json
import re
import subprocess

ID = "latency-rc16"
PIN = "60f6fcd8e9901b7996dad8c2e1daa40f26a799a12a6c580383418cedca672deb"


def check(base, load, digest):
    def require(ok, reason):
        if not ok:
            raise ValueError("Range replay " + reason)
    path = base/"evidence"/ID
    source = base.parent/"examples/conformance"/ID
    manifest = path/"manifest.json"
    require(digest(manifest) == PIN, "manifest")
    evidence = load(manifest)
    for folder, section in ((path, "files"), (source, "sources")):
        for name, expected in evidence[section].items():
            item = folder/name
            require(item.is_file() and digest(item) == expected, name)
    for f in (manifest,):
        p = subprocess.run(["ssh-keygen","-Y","verify","-f",path.parent/"notebook-rc2/allowed_signers",
                            "-I","jmax-build","-n","jmax-build","-s",str(f)+".sig"],
                           input=f.read_bytes(),capture_output=True,timeout=10)
        require(p.returncode == 0,"signature")
    prior = "c0d598f562843a623c87ded09eee45a6903c6539648fbf5d462e8e7dc92fca5a"
    new = "ded3076e0713c0060e2f94ec5af741cfc7a1d5f4c40f568d0c5df0f67c206384"
    totals = [tuple(map(int,m)) for m in re.findall(
        r"(\d+) passed; (\d+) failed; (\d+) ignored", (path/"workspace.log").read_text())]
    require(tuple(map(sum,zip(*totals))) == (3157,0,2), "workspace")
    for host, counts in (("linux",[0,0,0]), ("linux2",[5,4,5])):
        d = path/host
        lines = (d/"acceptance.log").read_text().splitlines()
        receipt = json.loads(lines[0])
        require(receipt["engines"]==[prior,new] and receipt["cases"]==144 and receipt["modes"]==3,
                "equivalence")
        require(lines[1:]==["PASS "+key for key in
            "entry boundaries job privacy payload protocol meter fields fragments stream_grants device_limits".split()],
            "boundary checks")
        install = (d/"install.log").read_text().splitlines()
        require(install[-1]=="I64(56)" and "I64(42)" in install and "jmax 0.1.33" in install,
                "installer cycle")
        for case,count in zip(["control","range","short"],counts):
            summary=load(d/(case+".score.json"))
            require(set(summary)=={"harvest","delivery","projection","variance"},"tasks")
            missed=0
            for task in summary.values():
                require(set(task)=={"direct","pinned","shared"},"paths")
                result=task["shared"]
                ratios=result["ratios"]
                require(len(ratios)==9 and all(r>0 for r in ratios) and
                        [i+1 for i,r in enumerate(ratios) if r>1.30]==result["missed"],"window ratios")
                missed+=len(result["missed"])
            require(missed==count,"comparison count")
    return evidence["tested"]

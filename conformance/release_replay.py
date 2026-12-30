"""Validate rc.6 evidence without awarding full-path or full-release credit."""
import re
import subprocess

ID = "release-rc6"
PIN = "07b614abad9a4526d88acd536c4f5fb9b8454c1e6de964324a067483502c9490"


def check(base, load, digest):
    def require(ok, reason):
        if not ok:
            raise ValueError("CPU replay " + reason)
    path = base/"evidence"/ID
    source = base.parent/"examples/conformance"/ID
    manifest = path/"manifest.json"
    require(digest(manifest) == PIN, "manifest")
    evidence = load(manifest)
    for folder, section in ((path, "files"), (source, "sources")):
        for name, expected in evidence[section].items():
            item = folder/name
            require(item.is_file() and digest(item) == expected, name)
    for f in (manifest, path/"SHA256SUMS"):
        p = subprocess.run(["ssh-keygen","-Y","verify","-f",path.parent/"notebook-rc2/allowed_signers",
                            "-I","jmax-build","-n","jmax-build","-s",str(f)+".sig"],
                           input=f.read_bytes(),capture_output=True,timeout=10)
        require(p.returncode == 0, "signature")
    sums = {name:sha for sha,name in (line.split() for line in (path/"SHA256SUMS").read_text().splitlines())}
    for tool in ("install.py", "offline.py"):
        require(sums[tool] == digest(source/tool), tool)
    builds = (path/"builds.log").read_text().splitlines()
    for target in ("linux", "linux2", "mac"):
        d = path/target
        manual, guide = load(d/"manual.json"), load(d/"notebook-rc5-cli_guide.txt")
        binary = manual["native"]
        require(binary == guide["native"] == builds[builds.index(target)+4], target)
        require(len(manual["cases"]) == 141 and all(c["state"] == "pass" for c in manual["cases"]), "manual")
        require(len(guide["cases"]) == 46 and all(c["exit"] == 0 for c in guide["cases"]), "guide")
        rust = (d/"rust.log").read_text()
        require(sum(map(int, re.findall(r"ok\. (\d+) passed; 0 failed",rust))) == 402, "Rust tests")
        calls = load(d/"continuity-rc5-permissions.txt")
        require(calls["runtime"] == binary and calls["denied_pairs"] == 8372 and calls["file_recovery"], "grants")
        cross = load(d/"cross.json")
        require(cross["native"] == binary and cross["mcp_recovered"] == cross["cli_recovered"] == 8, "limits")
        suite = load(d/"suites.json")
        require(suite["binary"] == binary and len(suite["results"]) == 14, "suites")
        if target.startswith("linux"):
            surface = load(d/"surface.json")
            require(surface["binary"] == binary and len(set(surface["help"])) == 99 and surface["resumed"], "offline")
            require((d/"disconnected.log").read_text().endswith("PASS disconnected CPU replay\n"), "container")
    require(builds[4] == builds[13] and builds[22] == builds[31], "repeat binary")
    return evidence["tested"]

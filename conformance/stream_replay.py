"""Validate rc.8 evidence without awarding full-path or full-release credit."""
import re
import subprocess

ID = "release-rc8"
PIN = "362b5a07fccb9b1b07a8e374e526354256324b7057f7bc071a2757cbf31ff902"


def check(base, load, digest):
    def require(ok, reason):
        if not ok:
            raise ValueError("Stream replay " + reason)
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
    for tool in ("install.py",):
        require(sums[tool] == digest(source/tool), tool)
    names = set(load(source/"surface.json")["help"])
    require(len(names)==99, "inventory")
    hashes = {}
    for target in ("linux", "linux2", "mac", "mac2"):
        d = path/target
        manual, guide = load(d/"manual.json"), load(d/"notebook-rc5-cli_guide.txt")
        binary = manual["native"]
        require(binary == guide["native"] == hashes.setdefault(target[:3], binary), target)
        require(len(manual["cases"]) == 141 and all(c["state"] == "pass" for c in manual["cases"]), "manual")
        require(len(guide["cases"]) == 46 and all(c["exit"] == 0 for c in guide["cases"]), "guide")
        rust = (d/"rust.log").read_text()
        require(sum(map(int, re.findall(r"ok\. (\d+) passed; 0 failed",rust))) == 445, "Rust tests")
        calls = load(d/"continuity-rc5-permissions.txt")
        require(calls["runtime"] == binary and calls["denied_pairs"] == 8372 and calls["file_recovery"], "grants")
        cross = load(d/"cross.json")
        require(cross["native"] == binary and cross["mcp_recovered"] == cross["cli_recovered"] == 8, "limits")
        suite = load(d/"suites.json")
        require(suite["binary"] == binary and len(suite["results"]) == 14, "suites")
        details = load(d/"native.json")
        require(details["binary"] == binary and set(details["results"]) == names | {"repl"}, "native commands")
        require(all(item["exit"] == 0 and item["output_bytes"] > 0 for item in details["results"].values()), "native output")
        fixtures = load(d/"fixtures.json")
        require(fixtures["binary"] == binary and len(fixtures["cases"]) == 40 and
                all(case["exit"] == 0 for case in fixtures["cases"].values()), "fixtures")
        controls = load(d/"boundaries.json")
        require(controls["binary"] == binary and controls["help"] == 99 and controls["stdin"] == 3
                and controls["mcp_grants"] and controls["project_isolation"]
                and len(controls["denied"]) == 9 and set(controls["denied"].values()) == {99}, "controls")
        stream = load(d/"stream.json")
        require(stream["binary"] == binary and stream["denied"] == 8372 and
                stream["invalid"] == stream["recovered"] == stream["tools"] == 92, "stream")
        protocol = load(d/"protocol.json")
        require(protocol["binary"] == binary and protocol["argv"] == 99 and protocol["independent_sessions"] == 2
                and protocol["shapes"] == 8 and protocol["mcp_pings"] == 100 and protocol["recovered"]
                and protocol["denied_streams"] == 2, "protocol")
        speed = load(d/"startup.json")
        require(speed["sha256"][2] == binary and set(speed["work"]) == {"eval","session","notebook"}
                and all(len(w["samples_ns"]) == 3 and all(len(x) == 36 for x in w["samples_ns"])
                        for w in speed["work"].values()), "speed")
        if target.startswith("mac"):
            gpu = load(d/"gpu.json")
            require(gpu["comparisons"] == 1884 and len(gpu["runs"]) == 2
                    and all(r["gpu"]["execution"]["api"] == "Metal" for r in gpu["runs"]), "GPU")
    for name in ("linux","linux2"):
        log = (path/"offline"/(name+".log")).read_text()
        require("PASS additional 40 command fixtures" in log and hashes["lin"] in log
                and log.endswith("PASS disconnected CPU replay\n"), "container")
    perf = load(path/"interactive.json")
    require(not perf["failures"] and len(perf["samples"]) == 88 and perf["executables"][1] == hashes["lin"], "interactive")
    archive = load(path/"archive.json")
    require(len(archive["versions"]) == 15 and len(archive["drivers"]) == 95
            and all(not r["exit"] for r in archive["drivers"]), "archive")
    literal = load(path/"literal.json")
    require(literal["binary"] == hashes["lin"] and len(literal["commands"]) == 177
            and len({r["path"] for r in literal["commands"]}) == 52
            and all(not r["exit"] for r in literal["commands"]), "literal")
    require(len(set(hashes.values())) == 2, "platforms")
    return evidence["tested"]

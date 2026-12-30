"""Validate rc.9 evidence without awarding full-path or full-release credit."""
import re
import subprocess

ID = "release-rc9"
PIN = "958be7f455e38e21aab771a1b4528bf19302dd2ccaacf0c3d1ba805af5320e16"


def check(base, load, digest):
    def require(ok, reason):
        if not ok:
            raise ValueError("Meter replay " + reason)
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
    thresholds = None
    for target in ("linux", "mac"):
        d = path/target
        manual, guide = load(d/"manual.json"), load(d/"notebook-rc5-cli_guide.txt")
        binary = manual["native"]
        require(binary == guide["native"] == hashes.setdefault(target[:3], binary), target)
        require(len(manual["cases"]) == 141 and all(c["state"] == "pass" for c in manual["cases"]), "manual")
        require(len(guide["cases"]) == 46 and all(c["exit"] == 0 for c in guide["cases"]), "guide")
        rust = (d/"rust.log").read_text()
        require(sum(map(int, re.findall(r"ok\. (\d+) passed; 0 failed",rust))) == 478, "Rust tests")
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
        refusals = {"--output-bytes":"error: output budget exceeded",
                    "--depth":"error: call depth budget exceeded",
                    "--work":"error: execution work budget exceeded"}
        require(all(r["refused"] == refusals for r in details["results"].values()), "three controls")
        meter = load(d/"meter.json")
        if thresholds is None:
            thresholds = meter["thresholds"]
        require(meter["binary"] == binary and meter["thresholds"] == thresholds and len(thresholds) == 3
                and all(set(v) == {"WORK","DEPTH"} and min(v.values()) > 1 for v in thresholds.values())
                and meter["repeats"] == 3 and meter["invalid_options"] == 15
                and meter["escaped"] == 6 and meter["streams"] == 3, "limits")
        install = load(d/"install.json")
        require(install["binary"] == binary and len(install["blocks"]) == 3
                and set(install["blocks"].values()) == {0}, "installer examples")
        projects = (d/"projects.log").read_text()
        require(all(k in projects for k in ("PASS C product", "PASS Rust C input", "PASS Python to C",
                                          "PASS pinned projects and SDK")), "projects")
        if target.startswith("mac"):
            gpu = load(d/"gpu.json")
            require(gpu["comparisons"] == 1884 and len(gpu["runs"]) == 2
                    and all(r["gpu"]["execution"]["api"] == "Metal" for r in gpu["runs"]), "GPU")
    for name in ("linux",):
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
    inventory = load(path/"meter-inventory.json")
    require(len(inventory) == 41 and sum(v["loops"] for v in inventory.values()) == 5095
            and sum(v["entries"] for v in inventory.values()) == 9492, "source inventory")
    workspace = (path/"linux/workspace.log").read_text()
    require("FAILED" not in workspace and sum(map(int, re.findall(r"ok\. (\d+) passed;",workspace))) == 2855,
            "Linux workspace")
    require(len(set(hashes.values())) == 2, "platforms")
    return evidence["tested"]

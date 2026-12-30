"""Validate rc.11 evidence without awarding full-path or full-release credit."""
import json
import re
import subprocess

ID = "release-rc11"
PIN = "c4c57b231454847cd4d6f1fb5f9be9439aa69974e6e41f4403d1b847a58ed002"


def check(base, load, digest):
    def require(ok, reason):
        if not ok:
            raise ValueError("Typed replay " + reason)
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
    def check_extra(d, binary):
        job = load(d/"job.json")
        require(job["binary"] == binary and job["direct"] == 99 and job["files"] == 2 and
                job["recovered"] == 3 and job["successful_calls"] == 12 and
                job["limited"] == {k:[True,True,False] for k in ["direct","batch","stream"]}, "shared job")
        text = load(d/"cli-text.json")
        require(text["binary"] == binary and len(text["cases"]) == 30 and
                all(x["expected"] and x["success"] and x["exit"] == 0 for x in text["cases"]), "CLI text")
        readme = load(d/"readme.json")
        require(readme["binary"] == binary and readme["repl"] == 42 and
                readme["determinant"] == 5 and len(readme["blocks"]) == 3, "introduction")
        cycle = load(d/"activation.json")
        require(cycle["steps"][-1]["sha256"] == binary and cycle["rejected"] == 5, "rollback")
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
        require(sum(map(int, re.findall(r"ok\. (\d+) passed; 0 failed",rust))) == 480, "Rust tests")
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
        stream = load(d/"stream_grants.json")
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
        refusals = {"--heap-bytes":"error: heap budget exceeded",
                    "--output-bytes":"error: output budget exceeded",
                    "--depth":"error: call depth budget exceeded",
                    "--work":"error: execution work budget exceeded"}
        require(all(r["direct_heap"] == 80 and r["refused"] == refusals for r in details["results"].values()), "four controls")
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
        check_extra(d, binary)
        device = load(d/"device_limits.json")
        require(device["binary"] == binary and device["invalid_heap"] == 12 and device["invalid_windows"] == 4
                and device["conflicting_flags"] and device["child_denied"] and device["recovery"] == 42
                and device["unsupported_refusal"] == (target == "linux"), "device controls")
        privacy = load(d/"privacy.json")
        require(privacy["binary"] == binary and privacy["private"] == 297 and
                privacy["invalid"] == 9 and privacy["recovery"] == 42, "sensitive markers")
        notebooks = load(d/"notebooks.json")
        require(notebooks["binary"] == binary and notebooks["old"] == speed["sha256"][1]
                and len(notebooks["cases"]) == 54, "notebook equivalence")
        limits = load(d/"notebook_limits.json")
        require(limits["binary"] == binary and limits["thresholds"] == {"WORK":21361,"DEPTH":20}
                and limits["output_boundary"] == 4945 and limits["repeats"] == 3, "notebook limits")
        literal = load(d/"literal.json")
        require(literal["binary"] == binary and len(literal["commands"]) == 177
                and len({r["path"] for r in literal["commands"]}) == 52
                and all(not r["exit"] for r in literal["commands"]), "literal")
        neural = load(d/"neural.json")
        require(neural["binary"] == binary and neural["comparisons"] == 642, "network")
        raw = (d/"workspace.log").read_text()
        passed = sum(map(int, re.findall(r"test result: (?:ok|FAILED)\. (\d+) passed;",raw)))
        require(binary in (d/"build.log").read_text(), "build")
        if target == "linux":
            require(passed == 2857 and "FAILED" not in raw, "Linux workspace")
            replica = path/"linux2"
            rebuild = (replica/"rebuild.log").read_text()
            require(binary in rebuild and sum(map(int, re.findall(r"ok\. (\d+) passed;",rebuild))) == 480, "rebuild")
            for name in ("boundaries","job","meter","notebook_limits","privacy","protocol","stream_grants"):
                require(load(replica/(name+".json")) == load(d/(name+".json")), name)
            interactive = load(path/"interactive.json")
            require(interactive["executables"] == speed["sha256"][1:] and interactive["failures"] == [], "interactive")
        else:
            require(passed == 2869 and raw.count("test result: FAILED") == 1 and
                    "snapshot_populates_per_channel_after_cpu_burn ... FAILED" in raw, "raw CPU diagnostic")
            logs = (d/"build.log").read_text() + (d/"device.log").read_text()
            samples = [json.loads(line) for line in logs.splitlines() if line.startswith("{")]
            require(len(samples) == 4 and all(s["scope"] == "whole-device" and s["source"] == "apple-smc-pstr"
                    and s["samples"] >= 4 and 4 <= s["seconds"] < 6 and s["joules"] > 0
                    and abs(s["joules"]/s["seconds"]-s["mean_watts"]) < 1e-9 for s in samples), "system energy")
            require(logs.count("(measured)") == 1 and logs.count("(est.)") == 3, "solver attribution")
    for name, n in (("models",6), ("inference",7), ("streaming",8), ("exchange",10)):
        require(len(load(path/"historical"/(name+".json"))) == n, name)
    require("PASS disconnected CPU replay" in (path/"offline.log").read_text(), "offline")
    require("JMax browser PASS" in (path/"browser.log").read_text(), "browser")
    return evidence["tested"]

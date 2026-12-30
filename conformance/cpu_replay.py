"""Validate rc.12 evidence without awarding full-path or full-release credit."""
import json
import re
import subprocess

ID = "release-rc12"
PIN = "ed0de1ee57784a22f74c21dabbb7031abad4a16a3e4c2fe508e33c2ae27b33ce"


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
    for target in ("linux", "mac", "linux2"):
        d = path/target
        manual, guide = load(d/"manual.json"), load(d/"notebook-rc5-cli_guide.txt")
        binary = manual["native"]
        require(binary == guide["native"] == hashes.setdefault(target[:3], binary), target)
        require(len(manual["cases"]) == 141 and all(c["state"] == "pass" for c in manual["cases"]), "manual")
        require(len(guide["cases"]) == 46 and all(c["exit"] == 0 for c in guide["cases"]), "guide")
        rust = (d/"rust.log").read_text()
        require(sum(map(int, re.findall(r"ok\. (\d+) passed; 0 failed",rust))) == 482, "Rust tests")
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
        if target != "linux2":
            activation = load(d/"guide_install.json")
            require(activation["binary"] == binary and len(set(activation["blocks"]))==4
                    and activation["results"]==["I64(42)","375"]
                    and activation["rollback"]=="0.1.33", "install guide")
        check_extra(d, binary)
        device = load(d/"device_limits.json")
        require(device["binary"] == binary and device["invalid_heap"] == 12 and device["invalid_windows"] == 4
                and device["conflicting_flags"] and device["child_denied"] and device["recovery"] == 42
                and device["unsupported_refusal"] == (target.startswith("linux")), "device controls")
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
        require("FAILED" not in raw and "0 failed" in raw, "workspace")
        payload = load(d/"payload.json")
        require(payload == dict(binary=binary, denied_files=100, denied_markers=400,
                                invalid_options=6, stdin_boundaries=6, cpu_invalid=5, recovery=42), "input")
        startup = load(d/"entry.json")
        require(startup["binary"] == binary and startup["recovery"] == 42
                and startup["checks"] == {name:dict(exit=code,entries=100,repeats=2)
                for name,code in [("JMAX_WORK_LIMIT",78),("JMAX_DEPTH_LIMIT",79),("JMAX_HEAP_BYTES",80)]},
                "native entry budgets")
        fragments = load(d/"fragments.json")
        require(fragments["binary"] == binary and fragments["cases"] == {
            f"{mode}-{case}": (0 if case == "exact" else 2)
            for mode in ("mcp","session") for case in ("exact","short","marker")
        }, "fragmented input")
        parity = load(d/"parity.json")
        trials = [t for r in parity["results"].values() for t in r["trials"]]
        require(parity["binary"] == binary and len(parity["results"]) == 6
                and sorted(t["status"] for t in trials) == [0]*11+[2]*3
                and all(t["status"] == t["isolated"] for t in trials), "numerical commands")
        if target.startswith("linux"):
            require(passed == 2859, "Linux workspace")
            cavity = load(d/"cavity.json")
            require(cavity["binary"] == binary and cavity["iterations"]==18 and cavity["workers"]==1
                    and cavity["converged"] and cavity["svg"] and 0<cavity["seconds"]<120, "cavity")
            if target == "linux2":
                for name in ("boundaries","job","meter","notebook_limits","privacy","protocol",
                             "stream_grants","payload","parity","notebooks"):
                    require(load(path/"linux"/(name+".json")) == load(d/(name+".json")), name)
                for run in ("interactive","control","retry"):
                    measurement = load(d/(run+".json"))
                    ids = speed["sha256"][1:]
                    expected = [ids[0],ids[0]] if run=="control" else ids
                    require(measurement["executables"]==expected and len(measurement["samples"])==88,
                            "replica performance inputs")
                    budgets = {"cold_ns":1.25, "warm_ns":1.15, "tail_ns":1.30, "peak_kib":1.10}
                    failed = [[task, metric] for task, ratios in measurement["ratios"].items()
                              for metric,value in ratios.items() if value > budgets[metric]]
                    require(failed == measurement["failures"], "replica performance disclosure")
            interactive = load(path/"interactive.json")
            require(interactive["executables"] == speed["sha256"][1:] and interactive["failures"] == [], "interactive")
            continue
        require(passed == 2872 and "snapshot_populates_per_channel_after_cpu_burn ... ok" in raw, "CPU diagnostic")
        build = (d/"build.log").read_text()
        repeat = (d/"repeat.log").read_text()
        require(repeat.splitlines()[0]==binary, "repeated executable")
        trace = (d/"device.log").read_text()+repeat
        standalone = [row.split("\t") for row in (d/"sample.tsv").read_text().splitlines()]
        require(len(standalone)==24 and all(row[:4]==[str(i),"CLPC","CPU Energy","nJ"]
                and int(row[4])>0 for i,row in enumerate(standalone)), "driver deltas")
        samples = [json.loads(line) for line in (build+trace).splitlines() if line.startswith("{")]
        cpu = [s for s in samples if s["source"]=="apple-clpc"]
        system = [s for s in samples if s["source"]=="apple-smc-pstr"]
        process = [s for s in samples if s["source"]=="macos-process"]
        require(len(cpu)==47 and all(s["scope"]=="system-cpu" and s["microjoules"]>0
                and 2 <= s["seconds"] < 3.5 and s["joules"]==s["microjoules"]/1e6 for s in cpu), "CPU intervals")
        counters = re.findall(r"CPU Energy\s+raw=(\d+)\s+unit=nJ\s+-> (\d+) uJ",trace)
        require(len(counters)==42 and all(int(nj)//1000==int(uj)==s["microjoules"]
                for (nj,uj),s in zip(counters,cpu[-42:])), "raw units")
        require(len(system)==1 and system[0]["scope"]=="whole-device" and system[0]["samples"]>=4
                and all(abs(s["joules"]/s["seconds"]-s["mean_watts"]) < 1e-9
                        for s in cpu+system), "system energy")
        require(len(process)==5 and all(s["measured"] and s["work_us"] >= 1200000 and
                s["marginal_uj"]>0 and s["repetitions"]>1 for s in process), "solver attribution")
    for name,n in (("models",6), ("inference",7), ("streaming",8), ("exchange",10), ("datasets",9)):
        rows = load(path/"historical"/(name+".json"))
        require(len(rows)==n and (name!="datasets" or all(r["pairs"]==45 for r in rows)), name)
    for file,marker in (("offline","PASS disconnected CPU replay"), ("browser","JMax browser PASS"),
                        ("continuity","PASS continuity"), ("arrays-linux","PASS arrays"), ("arrays-mac","PASS references")):
        require(marker in (path/(file+".log")).read_text(), file)
    for file in (path/"browser.log",path/"linux2/browser.log"):
        checks = file.read_text().splitlines()
        require(len(checks)==208 and checks[-1]=="JMax browser PASS" and all("PASS" in line for line in checks), "browser suite")
    return evidence["tested"]

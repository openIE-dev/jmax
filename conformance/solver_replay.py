"""Validate rc.13 evidence without awarding full-path or full-release credit."""
import json
import re
import subprocess

ID = "release-rc13"
PIN = "6a5340e9fede9aa0d12c0972448dcbe608284cfe911e351fef9058a4ef1fcf2a"


def check(base, load, digest):
    def require(ok, reason):
        if not ok:
            raise ValueError("Solver replay " + reason)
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
        if d.name == "linux2":
            return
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
        require(sum(map(int, re.findall(r"ok\. (\d+) passed; 0 failed",rust))) == 409, "Rust tests")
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
        check_extra(d, binary)
        if target != "linux2":
            fields = load(d/"fields.json")
            require(fields["binary"] == binary and len(set(fields["fields"])) == 15 and
                    fields["argv"] == 1500 and fields["stream"] == 45 and fields["recovery"] == 42, "fields")
            guides = load(d/"guides.json")
            runs = [c for r in guides["results"] for c in r["commands"]]
            require(guides["binary"] == binary and len(guides["results"]) == 15 and len(runs) == 22 and
                    all(c["exit"] == 0 for c in runs), "examples")
            install = load(d/"install.json")
            require(install["binary"] == binary and len(install["blocks"]) == 3
                    and set(install["blocks"].values()) == {0}, "installer examples")
            activation = load(d/"guide_install.json")
            require(activation["binary"] == binary and len(set(activation["blocks"]))==4
                    and activation["results"]==["I64(42)","375"]
                    and activation["rollback"]=="0.1.33", "install guide")
            literal = load(d/"literal.json")
            require(literal["binary"] == binary and len(literal["commands"]) == 177
                    and len({r["path"] for r in literal["commands"]}) == 52
                    and all(not r["exit"] for r in literal["commands"]), "literal")
            parity = load(d/"parity.json")
            trials = [t for r in parity["results"].values() for t in r["trials"]]
            require(parity["binary"] == binary and len(parity["results"]) == 6
                    and sorted(t["status"] for t in trials) == [0]*11+[2]*3
                    and all(t["status"] == t["isolated"] for t in trials), "numerical commands")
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
        require(passed == {"linux":3153, "linux2":3153, "mac":3166}[target], "release suite")
        solver = load(d/"solver.json")
        solves = solver["cavity"]
        require(solver["binaries"] == speed["sha256"][1:] and [x["workers"] for x in solves] == [None,1,4]
                and all(0 < x["ns"] < 120_000_000_000 and x["svg"] ==
                        "088389ea68a042272ea5d25e090a26c86310214a31671cc7c2eccbd4fa69a7d7" for x in solves), "solver")
        limits = solver["limits"]
        require([r["workers"] for r in limits] == [None,None,1,1,2,2,4,4] and
                all((r["accepted"],r["rejected"]) == (21798846,21798845) for r in limits)
                and len({r["svg"] for r in limits}) == 1, "worker budgets")
        if target.startswith("linux"):
            for run in ("fixed","placed","control"):
                report = load(d/(run+".json"))
                expected = solver["binaries"] if run != "control" else solver["binaries"][:1]*2
                require(report["executables"] == expected and len(report["samples"]) == 88, "performance inputs")
                budgets = {"cold_ns":1.25, "warm_ns":1.15, "tail_ns":1.30, "peak_kib":1.10}
                failures = [[task,metric] for task,ratios in report["ratios"].items()
                            for metric,v in ratios.items() if v > budgets[metric]]
                require(failures == report["failures"] and (run != "fixed" or not failures), "timing disclosure")
            continue
        trace = (d/"cpu.log").read_text()
        require(trace.startswith(binary) and "snapshot_populates_per_channel_after_cpu_burn ... ok" in raw, "CPU test")
        samples = [json.loads(line) for line in trace.splitlines() if line.startswith("{")]
        cpu = [s for s in samples if s["source"] == "apple-clpc"]
        process = [s for s in samples if s["source"] == "macos-process"]
        counters = re.findall(r"CPU Energy\s+raw=(\d+)\s+unit=nJ\s+-> (\d+) uJ",trace)
        require(len(counters) == len(cpu) == 30 and all(int(nj)//1000 == int(uj) == s["microjoules"] > 0
                for (nj,uj),s in zip(counters,cpu)), "raw units")
        require(len(process) == 3 and all(s["measured"] and s["marginal_uj"] > 0 for s in process), "process")
    lessons = load(path/"linux/lessons.json")
    require(lessons["binary"] == hashes["lin"] and len(lessons["results"]) == 9 and all("error" not in x and x["outputs"] for x in lessons["results"]), "tutorials")
    require(len(load(path/"history.json")) == 4, "historical replay")
    catalog = (path/"catalog.csv").read_text().splitlines()
    require(len(catalog) == 439 and sum(row.endswith(",review") for row in catalog) == 118, "inventory")
    solution = load(path/"linux/solution.json")
    resumed = load(path/"linux2/resumed.json")
    require(resumed["result"] == solution == load(path/"linux/batch.json")["result"]
            and resumed["reused"] == 33 and solution["count"] == 128, "resumed batch")
    proof = load(path/"linux/lean.json")
    require(proof["theorems"] == 22 and proof["missing_prover_rejected"]
            and proof["worst_reserve"] == "-971/500", "proof")
    require(load(path/"linux/offline.json")["rejected"] == 5, "offline activation")
    for target in ("linux","linux2"):
        sched = load(path/target/"scheduler.json")
        require(len(sched["pairs"]) == 80 and sched["binaries"] == load(path/target/"solver.json")["binaries"]
                and all(sorted(v["engine"] for v in pair) == [0,1] for pair in sched["pairs"]), "scheduler")
    browser = (path/"browser.log").read_text().splitlines()
    require(len(browser) == 208 and browser[-1] == "JMax browser PASS" and
            all("PASS" in r for r in browser), "browser")
    require(len((path/"linux2/access.log").read_text().splitlines()) == 4, "accessibility")
    for target in ("mac","linux"):
        extra = load(path/target/"extra.json")
        require(extra["binary"] == hashes[target[:3]] and len(extra["blocks"]) == 5 and
                len(extra["pairs"]) == 6 and all(a == b for a,b in extra["pairs"]) and
                extra["pairs"][-2] == ["rejected"]*2 and extra["pairs"][-1] == [4]*2, "dispatch")
        migration = load(path/target/"migration.json")
        require(migration["model.out"] == digest(path/target/"model.json"), "migration output")
        model = load(path/target/"model.json")
        require(model["schema"] == "jmax.lm.v1" and len(model["coefficients"]) == 4 and
                all(abs(x-y) < 1e-12 for x,y in zip(model["coefficients"],[.5,.5,0,.25])), "model")
    require((path/"linux/reference.log").read_text().count("PASS") == 3, "R and historical replay")
    diag = load(path/"linux2/diagnostic.json")
    require(diag["engines"] == load(path/"linux2/solver.json")["binaries"] and
            all(len(diag["series"][key]) == 55 for key in ("control","candidate")), "timing pairs")
    first = (path/"linux2/first.log").read_text()
    retry = (path/"linux2/retry.log").read_text()
    require("Timeout 30000ms exceeded" in first and "JMax Studio and remaining routes PASS" in retry
            and all(f"Dense grid, sparse ties, pin alignment, refinement and replay PASS {w}" in retry
                    for w in (390,1350)), "Studio retry")
    for target in ("linux","mac"):
        result = (path/target/"download.log").read_text()
        require(sums["install.py"] in result and "PASS verified release downloads" in result, "published release")
    return evidence["tested"]

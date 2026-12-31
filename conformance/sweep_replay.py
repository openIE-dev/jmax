"""Check signed browser, historical workflow and Linux timing receipts."""
import json
import re
import subprocess

ID = "browser-rc13"
PIN = "fd1529f778e7b440ff533d005cfd74efda3d5a2ff70d83963561b87bc78a6c97"


def check(base, load, digest):
    def require(ok, reason):
        if not ok:
            raise ValueError("Sweep replay " + reason)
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
        require(p.returncode == 0, "signature")
    import csv
    from statistics import median
    prior = path.parent/'release-rc13'
    def rows(root):
        with (root/'catalog.csv').open() as handle:
            return list(csv.DictReader(handle))
    original, current = rows(prior), rows(path)
    require(len(original) == len(current) == 438, "inventory")
    changed = []
    for old, new in zip(original, current):
        if old == new:
            continue
        require(old["evidence"] == "review" and new["evidence"] != "review" and
                {**old, "evidence": new["evidence"]} == new, "workflow identity")
        changed.append(new)
    require(len(changed) == 23 and sum(x["evidence"] == "review" for x in current) == 95, "coverage")
    guides = load(path/"linux/guides.json")
    require(set(guides) == {"assertions","closures","exceptions","fields","format","site","smith"}
            and guides == load(path/"mac/guides.json"), "guide replay")
    for target in ("linux", "mac"):
        station = (path/target/"station.log").read_text()
        require("PASS analytic project 964 sample times" in station and
                "PASS offline station round trip and altered loader rejection" in station, "station")
    require((path/"mac/julia.log").read_text().endswith("PASS\n"), "Julia")
    engines = load(prior/"linux/solver.json")["binaries"]
    for cpu in (8,9):
        timing = load(path/f"linux/cpu{cpu}.json")
        require(timing["cpu"] == cpu and timing["engines"] == engines, "CPU assignment")
        for group in ("control", "candidate"):
            data = timing["series"][group]
            require(len(data) == 55 and all(a > 0 and b > 0 for a,b in data), "cold sample")
            require(all(median(b/a for a,b in data[i:i+11]) <= 1.25 for i in range(0,55,11)), "cold budget")
        service = load(path/f"linux/resident{cpu}.json")
        require(service["sha256"] == engines[1] and service["cpu"] == cpu and
                set(service["tasks"]) == {"projection","delivery","variance","harvest"}, "resident")
        for task in service["tasks"].values():
            require(len(task) == 55 and all(row["session"] > 0 and row["cold"] > 0 for row in task),
                    "resident sample")
    for cpu in (8,9):
        fixed = load(path/f"linux/perf{cpu}.json")
        limits = dict(cold_ns=1.25, warm_ns=1.15, tail_ns=1.30, peak_kib=1.10)
        require(fixed["executables"] == engines and not fixed["failures"] and
                len(fixed["ratios"]) == 4 and len(fixed["samples"]) == 88 and
                all(0 < values[k] <= v for values in fixed["ratios"].values() for k,v in limits.items()),
                "interactive budgets")
        pressure = load(path/f"linux/busy-cpu{cpu}.json")
        require(pressure["cpu"] == cpu and pressure["engines"] == engines, "pressure pairing")
        for group in ("control", "candidate"):
            pairs = pressure["series"][group]
            require(len(pairs) == 55 and all(a > 0 and b > 0 for a,b in pairs), "competition")
            failures = sum(median(b/a for a,b in pairs[i:i+11]) > 1.25 for i in range(0,55,11))
            require(failures == int(cpu == 9 and group == "control"), "contention result")
        busy = load(path/f"linux/busy-resident{cpu}.json")
        require(busy["sha256"] == engines[1] and busy["cpu"] == cpu and
                busy["tasks"].keys() == service["tasks"].keys() and
                all(len(rows) == 55 for rows in busy["tasks"].values()), "busy client")
    require("PASS session retirement" in (path/"linux/client.log").read_text(), "session lifetime")
    require("PASS 23 pinned blocks" in (path/"mac/sources.log").read_text(), "block pins")
    independent = (path/"mac/studio.log").read_text()
    require("PASS independent Studio" in independent and
            "PASS bounded sweep, field screening and recovery 80" in independent, "independent replay")
    for width in (390, 1350):
        times = re.findall(rf"^Margin refinement ms {width} (\d+)$", independent, re.M)
        require(len(times) == 1 and 0 < int(times[0]) < 30000, "refinement time")
    for target in ("linux","mac"):
        require("PASS hybrid traces and generated Rust controllers" in (path/target/"controllers.log").read_text(),
                "controller")
    refs = (path/"linux/references.log").read_text()
    require("PASS built-in and manual convolution" in refs and
            all(refs.count(f"PASS {mode} 22 vectors") == 2 for mode in ("fresh", "incremental")),
            "convolution")
    exports = (path/"linux/exports.log").read_text()
    require("PASS hybrid browser" in exports and "PASS profile comparison" in exports and
            len(set(load(path/"linux/profile.json")["runs"])) == 3, "exports")
    for cpu in (8,9):
        timing = load(path/f"linux2/cpu{cpu}.json")
        require(timing["cpu"] == cpu and timing["engines"] == engines, "second host")
        for group in ("control","candidate"):
            pairs = timing["series"][group]
            require(len(pairs) == 55 and all(a>0 and b>0 for a,b in pairs), "second samples")
            failures = sum(median(b/a for a,b in pairs[i:i+11])>1.25 for i in range(0,55,11))
            require(failures == (cpu-7 if group == "control" else 0), "second timings")
        batch = load(path/f"linux2/resident{cpu}.json")
        require(batch["sha256"] == engines[1] and batch["cpu"] == cpu and
                batch["tasks"].keys() == service["tasks"].keys() and
                all(len(rows)==55 for rows in batch["tasks"].values()), "second client")
    for target in ("linux", "linux2"):
        launcher = (path/target/"launcher.log").read_text()
        require("PASS automatic selection" in launcher and "PASS restricted selection" in launcher, "launcher")
    second = (path/"linux2/studio.log").read_text()
    require("PASS independent Studio" in second and "Margin refinement ms 390 10217" in second and
            "Margin refinement ms 1350 10158" in second, "second browser")
    for name, missed in (("perf8", []), ("perf9", [["delivery","tail_ns"]]), ("interactive", [])):
        full = load(path/f"linux2/{name}.json")
        require(full["executables"] == engines and len(full["samples"]) == 88 and
                full["failures"] == missed and
                [[task,metric] for task, values in full["ratios"].items() for metric,value in values.items()
                 if value > limits[metric]] == missed, "second budgets")
    repeat = load(path/"linux2/tail.json")
    require(repeat["engines"] == engines and repeat["cpu"] == 9, "tail pairing")
    for group in ("candidate", "control"):
        data = repeat["series"][group]
        require(len(data)==55 and sum(median(b/a for a,b in data[i:i+11])>1.30
                for i in range(0,55,11)) == int(group=="control"), "tail replay")
    for log in ("before.log", "live.log"):
        run = (path/log).read_text().splitlines()
        require("PASS bounded sweep, field screening and recovery 80" in run and
                "Kernel URL revision PASS cd6b4f7bcc53c2b9ece0" in run and
                "JMax browser PASS" in run, "browser")
        for width in (390, 1350):
            require(all(f"{case} PASS {width}" in run for case in
                        ("Unpinned band minimum and atomic apply", "Studio", "Project permissions")),
                    "Studio workflow")
    return evidence["tested"]

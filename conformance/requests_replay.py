"""Replay rc.25 against fixed rc.24 identities and validate native controls."""
from status_replay import validate_study

ID = "typed-rc25"
PIN = "a3f0fe5bc515a4c9608926f3fdaf8c9221a9d8114aac62b5be2b922299a6fb66"
ARM = "26b3e08bae39688c164ec507674ed0a8648e41f23758ef007c0d53a2db5b7fb2"
WINDOWS = "86b8d814108cc128de6dfd898555b94a8dff7093684a576e79ef4eb197b39ed2"
LINUX = "36df12f1874e5e91530a69dc3c80519bf16f6735ede8d20a8896409385c4b2d6"


def check(base, load, digest):
    def require(ok, name):
        if not ok:
            raise ValueError("Typed study " + name)

    tested = validate_study(base, load, digest, ID, PIN, "Typed", "latency-rc24",
                            (30, 1), (ARM, WINDOWS))
    path = base / "evidence" / ID
    environment = load(path / "environment.json")
    for host, run in environment.items():
        num_cores = 16 if host == "linux" else 32
        first = run["interrupted"]
        require(first["end"] < run["start"] and first["unfinished_rounds"] ==
                (26 if host == "linux" else 8), host + " collection history")
        segments = [first, run, *run.get("additional", [])]
        labels = [name for entry in segments for name in entry["scored"]]
        expected = (["tier2", "tier0"] if host == "linux" else
                    [f"tier{t} {s}" for t in (2, 0) for s in ("original", "confirm", "fresh")])
        require(labels == expected and (host == "linux" or run["unfinished_rounds"] == 31),
                host + " study order")
        end = ""
        for entry in segments:
            cpu = entry["cpu"]
            require(cpu["of_cores"] == num_cores and cpu["readings"] > 0
                    and 0 <= cpu["others_median_cores"] <= cpu["others_most_cores"] <= num_cores
                    and end < entry["start"] < entry["end"] and entry["seconds"] > 0,
                    host + " slot record")
            end = entry["end"]
    arm = load(path / "arm64/native-report.json")
    symbolic = load(path / "arm64/integrals.json")
    require(arm["version"] == "0.1.34-rc.25" and symbolic["binary"] == ARM, "ARM identity")
    for host in ("linux", "linux2"):
        native = load(path / host / "native-report.json")
        require(native == dict(arm, binary=LINUX, machine="x86_64"), host + " answers")
        integrals = load(path / host / "integrals.json")
        require(integrals["binary"] == LINUX and integrals["results"] == symbolic["results"]
                and len(integrals["rejected"]) == 12 and integrals["corruptions"] == 9,
                host + " symbolic controls")
        require(load(path / host / "lifecycle.json") == dict(entries=100, refused=200,
                recovery=42, protocols=4, changed=True, address_cases=10), host + " installer")

    cases = load(base.parent / "examples/conformance/release-rc13/entry_cases.json")
    budgets = {"work", "depth", "heap-bytes"}

    def positive(record, expected):
        return set(record) == expected and all(type(n) is int and n > 1 for n in record.values())

    for source, binary in (("arm64/direct.json", ARM), ("linux/isolated.json", LINUX)):
        run = load(path / source)
        require(run["sha256"] == binary and run["cases"].keys() == cases.keys(), source)
        for name, row in run["cases"].items():
            require("error" not in row and row["exit"] == 0 and row["bytes"] > 0
                    and positive(row["minima"], budgets), source + " " + name)
            if binary == LINUX and row["files"]:
                require(row["withheld"] is True, "file withholding " + name)
    require(sum(bool(r["files"]) for r in run["cases"].values()) == 56, "file coverage")
    mac = "92414383655fbd5a4ce5e866625730a4b1e24caad5dc19501b766e2bb61d27e8"
    require(load(path / "mac-arm64/native-report.json") ==
            dict(arm, binary=mac, system="Darwin", machine="arm64"), "Mac numerical controls")
    exact = load(path / "mac-arm64/integrals.json")
    require(exact["binary"] == mac and exact["results"] == symbolic["results"]
            and len(exact["rejected"]) == 12 and exact["corruptions"] == 9, "Mac symbolic controls")
    limits = load(path / "arm64/limits.json")
    grants = limits["grants"]
    require(load(path / "mac-arm64/limits.json") == dict(limits, grants=dict(grants, native=mac)),
            "Mac limits and recovery")
    budgets.update(("input-bytes", "output-bytes"))
    for target, pin in (("linux", LINUX), ("mac-arm64", mac)):
        require(load(path / target / "grants.json") == dict(grants, native=pin), "scoped permissions")
        controls = load(path / target / "json-limits.json")
        require(controls.keys() == arm["answers"].keys(), "case coverage")
        for key, row in controls.items():
            limits = row["limits"]
            require(positive(limits, budgets) and
                    row["refusals"] == dict(batch=list(limits), stream=list(limits)), "limit " + key)
        history = load(path / target / "history.json")
        require(history["withheld"] == ["batch", "stream"] and history["binary"] == pin and set(history["cases"]) == {"scalar", "range", "vector"},
                "history coverage")
        for key, row in history["cases"].items():
            require(row["frames"] == 12 and set(row["limits"]) == {"batch", "stream"}
                    and all(positive(r, budgets) for r in row["limits"].values()), "history " + key)
    reasons = dict(negative="window length", fractional="window length", length="window length",
                   product="million", compute="Iteration budget", result="result size",
                   nesting="nesting", operators="depth")
    for run in load(path / "worker-results.json")["runs"]:
        recovery = run["recovery"]
        require(recovery.keys() == reasons.keys(), "browser controls")
        for name, attempts in recovery.items():
            require(len(attempts) == 2 and attempts[0] == attempts[1]
                    and attempts[0]["blocked"] is True and reasons[name] in attempts[0]["reason"]
                    and attempts[0]["after"] == 42, "browser recovery " + name)
    return tested

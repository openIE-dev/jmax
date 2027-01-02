"""Replay rc.25 against fixed rc.24 identities and validate native controls."""
from status_replay import validate_study

ID = "typed-rc25"
PIN = "4a40bf1a0d65f8e406b6a6243e660966df7504c1f6b885d1ea0498391bfd20aa"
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
    grants = load(path / "arm64/limits.json")["grants"]
    require(load(path / "linux/grants.json") == dict(grants, native=LINUX), "scoped permissions")
    budgets.update(("input-bytes", "output-bytes"))
    controls = load(path / "linux/json-limits.json")
    require(controls.keys() == arm["answers"].keys(), "case coverage")
    for key, row in controls.items():
        limits = row["limits"]
        require(positive(limits, budgets) and
                row["refusals"] == dict(batch=list(limits), stream=list(limits)), "limit " + key)
    history = load(path / "linux/history.json")
    require(history["withheld"] == ["batch", "stream"] and history["binary"] == LINUX and set(history["cases"]) == {"scalar", "range", "vector"},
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

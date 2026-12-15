"""Verify the Studio source debugger replay on the same example at both sizes."""
from pathlib import Path
import re

ID = "studio-debugger-0.1.0"
MANIFEST = "a065df61eb4e87fc54f701ddc0f07c91a384fc33a5ed07518e5ec12e8ccbd57c"
SOURCE = Path(__file__).resolve().parents[1] / "examples/conformance/development/debugger"
LABELS = {
    "manifest.json": "Debugger manifest",
    "debug-390.json": "Phone trace",
    "debug-1350.json": "Desktop trace",
    "candidate.log": "Debugger candidate",
    "live.log": "Production run",
    "replay.log": "Isolated replay",
    "rust.log": "Rust trace tests",
    "debug-assets.log": "Deployed debugger",
}


def require(ok, label):
    if not ok:
        raise ValueError("Invalid debugger evidence for " + label)


def check(base, load, digest):
    folder = base / "evidence" / ID
    manifest = folder / "manifest.json"
    require(manifest.is_file() and digest(manifest) == MANIFEST, "manifest")
    data = load(manifest)
    require(data["criteria"] == ["K03"] and all(re.fullmatch("[0-9a-f]{40}", data[k])
            for k in ("rust", "web")), "scope")
    for root, group, keys in (
        (SOURCE, "example", {"run.mjs", "debug.mjs", "reserve.jm", "README.md"}),
        (folder, "evidence", LABELS.keys() - {"manifest.json"}),
    ):
        require(set(data[group]) == keys, "files")
        for key, fingerprint in data[group].items():
            path = root / key
            require(path.is_file() and digest(path) == fingerprint, key)
    traces = []
    for width in (390, 1350):
        run = load(folder / f"debug-{width}.json")
        require(run.pop("width") == width and run["steps"] == "Step 1 / 17", "source steps")
        require(run["stack"] == ["consumeLine 4", "reserveLine 8", "scriptLine 15"], "stack")
        require(run["hit"] == {"seconds": 30, "watts": 1.3} and run["watch"] == "39" and
                run["caller"] == dict(run["hit"], budget=36) and
                run["script"] == {"normal": 12, "budget": 36, "duration": 30}, "bindings")
        require(run["failed"] == {"seconds": 0, "watts": 0.8} and all(text in run["fault"] for text in
                ("Window must be positive", "consume at 3:3", "reserve at 8:14", "script at 14:14")), "failure")
        require(run["remaining"] == -3 and run["recovered"] == run["result"] ==
                "Finished · result [12,-3]", "recovery")
        traces.append(run)
    require(traces[0] == traces[1], "agreement")
    for mode in ("candidate", "live", "replay"):
        lines = (folder / (mode + ".log")).read_text().splitlines()
        require(lines == sorted(f"Debug {case} PASS {width}" for width in (390, 1350) for case in
                ("nested calls, conditional stop, frames and watch",
                 "invalid condition, runtime failure, edit and replay")), mode)
    native = (folder / "rust.log").read_text()
    require(all(f"ok. {n} passed; 0 failed" in native for n in (51, 32, 101)) and
            all(f"debug::tests::{name} ... ok" in native for name in
                ("bounded", "recursion", "nested_calls_and_bindings", "recover")), "Rust")
    assets = (folder / "debug-assets.log").read_text()
    require(all(s in assets for s in ("/studio/", "/studio-kernel", "_bg.wasm")) and
            all(re.fullmatch(r"PASS [0-9a-f]{64} https://charlot-lang\.dev/\S+", s)
                for s in assets.splitlines()), "assets")
    return data

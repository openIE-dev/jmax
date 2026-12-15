"""Check reproducible Studio access evidence and its deployed offline package."""
from pathlib import Path

ID = "studio-8bb7870b10e5"
MANIFEST = "7df57c02a5cd9add6d420fc93e9ac8f3b370a9130176e3f067c5936d2840f54d"
SOURCE = Path(__file__).resolve().parents[1] / "examples/conformance/development/studio-access"
LABELS = {
    "access.json": "Access manifest",
    "access-candidate.log": "Candidate checks",
    "access-live.log": "Live checks",
    "access-replay.log": "Isolated replay",
    "access-site.log": "Site fingerprints",
    "access-results.json": "Accessibility and cache results",
}


def require(ok, label):
    if not ok:
        raise ValueError("Invalid access evidence for " + label)


def check(base, load, digest):
    folder = base / "evidence" / ID
    manifest = folder / "access.json"
    require(manifest.is_file() and digest(manifest) == MANIFEST, "manifest")
    record = load(manifest)
    require("studio-" + record["web"][:12] == ID and len(record["web"]) == 40 and
            record["criteria"] == ["K05"], "scope")
    for root, entries, names in (
        (SOURCE, record["examples"], {"access.mjs", "run.mjs", "README.md"}),
        (folder, record["evidence"], LABELS.keys() - {"access.json"}),
    ):
        require(set(entries) == names, "files")
        for file, sha in entries.items():
            p = root / file
            require(p.is_file() and digest(p) == sha, file)

    for mode in ("candidate", "live", "replay"):
        checks = (folder / f"access-{mode}.log").read_text().splitlines()
        require(len(checks) == 4 and all(c.endswith(" PASS") for c in checks), "checks")
        for case in ("tab escape", "forced colors", "offline startup", "renderer crash"):
            require(any(case in c for c in checks), case)

    result = load(folder / "access-results.json")
    require(result["viewports"] == [[1350, 920], [640, 400], [320, 568]], "layout")
    require(len(result["contrast"]) == 3 and all(7 <= v <= 21 for v in result["contrast"]), "contrast")
    require({"Source editor untitled.jm", "Calculation output", "Run", "Project explorer",
             "Workspace settings"}.issubset(result["labels"]), "accessibility names")
    require(result["results"] == [42, 63], "recovery")
    paths = result["copy"]["paths"]
    require(all(p.startswith("/studio/__saved/") for p in paths) and
            any(p.endswith(".wasm") for p in paths) and any(p.endswith("studio/index.html") for p in paths), "assets")
    snapshot = result["copy"]["name"].removeprefix("jmax-studio-shell-")
    lines = (folder / "access-site.log").read_text().splitlines()
    require(len(snapshot) == 64 and
            f"PASS {snapshot} https://charlot-lang.dev/studio/snapshot.{snapshot[:16]}.json" in lines and
            any(l.startswith("PASS ") and l.endswith(" https://charlot-lang.dev/studio/restore.js") for l in lines),
            "verified bundle")
    return record

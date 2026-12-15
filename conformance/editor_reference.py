"""Evidence for the Studio editor and saved project workflows."""
from pathlib import Path

ID = "studio-542f8c5e94e9"
MANIFEST = "289b67ba70dd77aad0739e1cf2fcf991d44f33e40ed6e66317360305f4047b25"
SOURCE = Path(__file__).resolve().parents[1] / "examples/conformance/development/project-editor"
LABELS = {
    "project.json": "Editor manifest",
    "project-kernel.log": "Compiler replay",
    "project-candidate.log": "Candidate checks",
    "project-live.log": "Live editor",
    "project-replay.log": "Study replay",
    "project-regressions.log": "Kernel regressions",
    "project-storage.log": "Storage faults",
    "project-site.log": "Deployed assets",
}
INPUTS = {"calibration.jmx", "check.mjs", "project-editor.mjs", "run.mjs", "project.mjs", "README.md", "storage.mjs", "backups.mjs"}


def require(ok, label):
    if not ok:
        raise ValueError("Invalid project evidence for " + label)


def check(base, load, digest):
    folder = base / "evidence" / ID
    manifest = folder / "project.json"
    require(manifest.is_file() and digest(manifest) == MANIFEST, "manifest")
    record = load(manifest)
    require("studio-" + record["web"][:12] == ID and record["criteria"] == ["K02", "U05"], "scope")
    require(record["rust"] != record["web"] and len(record["rust"]) == len(record["web"]) == 40, "revisions")
    for root, expected, names in (
        (SOURCE, record["examples"], INPUTS),
        (folder, record["evidence"], LABELS.keys() - {"project.json"}),
    ):
        require(set(expected) == names, "files")
        for name in names:
            path = root / name
            require(path.is_file() and digest(path) == expected[name], name)

    fixture = load(SOURCE / "calibration.jmx")
    require(len(fixture["files"]) == 4 and fixture["active"] == 0, "project")
    require(fixture["files"][2]["name"] == "实验/校准/增益.jm", "relative path")
    for mode in ("candidate", "live", "replay"):
        lines = (folder / f"project-{mode}.log").read_text().splitlines()
        expected = [
            f"Project {kind} PASS {width} {detail}"
            for kind, detail in (
                ("symbols", "Unicode include, signature, help, completion, F12, rename, collision, diagnostics, 20 to 45 W"),
                ("recovery", "v1 migration, damaged JSON, checksum, backup, rollback, fresh results and tab conflict"),
            )
            for width in (390, 1350)
        ]
        require(sorted(lines) == sorted(expected), mode)
    kernel = (folder / "project-kernel.log").read_text().splitlines()
    require(kernel == [
        "WASM " + record["engine"],
        "PROJECT " + record["examples"]["calibration.jmx"],
        "PASS Unicode paths, 3 files, 3 references, 20 W, 15 W isolated, 45 W recalibrated, 6 diagnostics and 5 rename guards",
    ], "kernel")
    require((folder / "project-storage.log").read_text().strip() == "PASS 4 blocked storage writes, independent checkpoints and unrecoverable primary preserved", "storage")
    regressions = (folder / "project-regressions.log").read_text().splitlines()
    require("WASM " + record["engine"] in regressions, "regression runtime")
    for prefix in ("PASS assertions", "PASS exceptions", "PASS 297 Julia cases", "PASS 56 modules 5595 anchors",
                   "PASS 257 generated inputs", "PASS exact diagnostic remap", "PASS 5 rejected inputs"):
        require(sum(s.startswith(prefix) for s in regressions) == 1, prefix)
    site = (folder / "project-site.log").read_text().splitlines()
    n = len(site) - 1
    require(n >= 70 and site[-1] == f"{n} of {n} matched", "asset count")
    urls = {}
    for line in site[:-1]:
        status, sha, url = line.split()
        require(status == "PASS" and len(sha) == 64 and url not in urls, "deployment")
        urls[url] = sha
    require("https://charlot-lang.dev/studio/" in urls, "application")
    for key, url in record["urls"].items():
        require(key in ("engine", "loader") and urls.get(url) == record[key], key)
    require(set(record["urls"]) == {"engine", "loader"}, "runtime")
    return record

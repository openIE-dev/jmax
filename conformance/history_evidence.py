"""Pinned browser receipts and independent replay for notebook history."""
from pathlib import Path
import hashlib
import json
import re

ID = "notebook-history-0.1.0"
MANIFEST = "ae40d10473292ccb588877bc4cdb876a03182d7b292dd215748c9e665eea73fa"
SOURCE = Path(__file__).resolve().parents[1] / "examples/conformance/development/history"
LABELS = {
    "manifest.json": "History manifest",
    "phone.jmh": "Signed phone project",
    "desktop.jmh": "Signed desktop project",
    "sessions.json": "Three browser runs",
    "linux.json": "Linux recovery",
    "mac.json": "Apple silicon recovery",
    "history-assets.log": "Deployed runtime",
}
KINDS = ["start", "permission", "save", "merge", "permission", "restore"]


def require(ok, reason):
    if not ok:
        raise ValueError("Invalid notebook history evidence for " + reason)


def fingerprint(value):
    raw = json.dumps(value, separators=(",", ":"), ensure_ascii=False).encode()
    return hashlib.sha256(raw).hexdigest()


def inspect_chain(file, env):
    # The platform checks verify the ECDSA signatures. Reconstruct each
    # parent and the editor's grant here without a cryptographic dependency.
    header = file.copy()
    log = header.pop("log")
    require(header["format"] == "jmax.history.v1" and header["env"] == env, "environment")
    require([entry["body"]["kind"] for entry in log] == KINDS, "events")
    ids = [fingerprint(header)]
    for entry in log:
        require(entry["body"]["prev"] == ids[-1] and re.fullmatch("[a-f0-9]{128}", entry["sig"]), "chain")
        ids.append(fingerprint(entry["body"]))
    start, grant, update, merge, revoke, restore = [entry["body"] for entry in log]
    proposal = merge["proposal"]["body"]
    require(grant["role"] == "editor" and revoke["role"] == "reader" and
            proposal["author"] == revoke["key"] == grant["key"] != file["owner"], "editor")
    require(proposal["prev"] == proposal["grant"] == ids[2] and merge["choices"] == ["remote"] and
            restore["target"] == ids[1], "merge and restore")
    expected = [["let watts = 2.0", "let seconds = 10.0", "let cap = 50.0"],
                ["let watts = 3.0", "let seconds = 12.0", "let cap = 50.0"],
                ["let watts = 4.0", "let seconds = 10.0", "let cap = 60.0"]]
    for row, sources in zip([start, update, proposal], expected, strict=True):
        require([cell["source"] for cell in row["cells"]] == sources + ["cap - watts * seconds"], "inputs")
    return ids[-1]


def check(base, load, digest):
    folder = base / "evidence" / ID
    manifest = folder / "manifest.json"
    require(manifest.is_file() and digest(manifest) == MANIFEST, "manifest")
    data = load(manifest)
    require(data["criteria"] == ["L05"] and re.fullmatch("[a-f0-9]{40}", data["web"]), "scope")
    for root, group, keys in (
        (SOURCE, "example", {"run.mjs", "history.mjs", "lock.json", "marker.jmh", "README.md", "check.mjs"}),
        (folder, "evidence", LABELS.keys() - {"manifest.json"}),
    ):
        require(set(data[group]) == keys, "files")
        for key, checksum in data[group].items():
            path = root / key
            require(path.is_file() and digest(path) == checksum, key)
    lock = load(SOURCE / "lock.json")
    assets = (folder / "history-assets.log").read_text().splitlines()
    require(f'PASS {lock["runtime"]} {lock["url"]}' in assets and
            any(line.endswith(" https://charlot-lang.dev/notebook/") for line in assets), "runtime")
    ids = [inspect_chain(load(p), lock["env"]) for p in
           (SOURCE / "marker.jmh", folder / "phone.jmh", folder / "desktop.jmh")]
    require(len(set(ids)) == 3 and ids[0] == lock["head"], "pinned heads")
    runs = load(folder / "sessions.json")
    require(set(runs) == {"candidate", "live", "isolated"}, "runs")
    heads = set()
    for mode, sessions in runs.items():
        require([v["width"] for v in sessions] == [390, 1350], "screen sizes")
        for idx, row in enumerate(sessions, 1):
            require(re.fullmatch("[a-f0-9]{64}", row["head"]) and
                    (mode != "live" or row["head"] == ids[idx]), "browser head")
            heads.add(row["head"])
            require(row["env"] == lock["env"] and row["runtime"] == lock["runtime"] and
                    row["ops"] == KINDS and row["roles"] == ["owner", "editor", "reader"] and
                    row["conflicts"] == ["remote"] and row["revisions"] == [1, 3, 4, 6] and
                    row["values"] == row["checks"] == [30, 14, 12, 30], "browser results")
    require(len(heads) == 6, "independent projects")
    for name, system, arch in [("linux", "linux", "x64"), ("mac", "darwin", "arm64")]:
        receipts = load(folder / (name + ".json"))
        require([r["head"] for r in receipts] == ids, "host coverage")
        for result in receipts:
            require(result["system"] == system and result["arch"] == arch and
                    result["results"] == [30, 30, 14, 12, 12, 30] and result["signatures"] == 7 and
                    result["alteredMerge"] == "rejected" and result["restored"] ==
                    ["let watts = 4.0", "let seconds = 12.0", "let cap = 60.0", "cap - watts * seconds"],
                    "offline recovery")
    return data

"""Bind I04 to the exact Rust source, two kernel runs, Lean and live notebook."""
from fractions import Fraction
from pathlib import Path
import hashlib
import json
import math

ID = "certify-0.1.0"
MANIFEST = "5ae9d7514d12b581a77f39438257566b14ba0113cd26a393a6d9da2b010efd39"
SOURCE = Path(__file__).resolve().parents[1] / "examples/conformance/development/certified"
LABELS = {
    "manifest.json": "Proof manifest",
    "study.jmnb": "Power notebook",
    "certificate.json": "Dependencies and bounds",
    "Bounds.lean": "Lean replay",
    "axioms.txt": "Axiom report",
    "native.json": "First proof host",
    "second.json": "Second Linux host",
    "apple.json": "Apple silicon checks",
    "apple-certificate.json": "Apple silicon certificate",
    "proof-390.json": "Phone results",
    "proof-1350.json": "Desktop results",
    "candidate.log": "Candidate checks",
    "live.log": "Production checks",
    "replay.log": "Isolated replay",
    "notebook-assets.log": "Deployed files",
}


def require(ok, label):
    if not ok:
        raise ValueError("Invalid notebook proof evidence for " + label)


def check(base, load, digest):
    folder = base / "evidence" / ID
    manifest = folder / "manifest.json"
    require(manifest.is_file() and digest(manifest) == MANIFEST, "manifest")
    data = load(manifest)
    require(data["criteria"] == ["I04"] and len(data["web"]) == 40 and
            len(set(data["hosts"])) == 3, "scope")
    for root, group, keys in (
        (SOURCE, "example", {"Cargo.toml", "Cargo.lock", "src/Bounds.lean", "src/main.rs",
                             "src/model.rs", "proof.mjs", "run.mjs", "power.jmnb", "verify.py", "README.md"}),
        (folder, "evidence", LABELS.keys() - {"manifest.json"}),
    ):
        require(set(data[group]) == keys, "files")
        for key, fingerprint in data[group].items():
            path = root / key
            require(path.is_file() and digest(path) == fingerprint, key)
    trial = load(folder / "native.json")
    meta = load(folder / "certificate.json")
    book = load(folder / "study.jmnb")
    require(digest(SOURCE / "power.jmnb") == digest(folder / "study.jmnb") == meta["source_sha256"], "book")
    require(load(folder / "second.json") == trial and trial["receipt"] == digest(folder / "certificate.json"),
            "independent rerun")
    require(trial["proof"] == meta["lean_sha256"] == digest(folder / "Bounds.lean") and
            meta["axioms_sha256"] == digest(folder / "axioms.txt"), "proof and axioms")
    require(meta["engine"]["version"] == "jmax 0.1.33" and meta["prover"]["version"].startswith("Lean (version 4.36.0")
            and meta["engine"]["fresh"] and all(meta[x]["exit"] == 0 for x in ["engine", "prover"]), "tools")
    apple = load(folder / "apple-certificate.json")
    witness = load(folder / "apple.json")
    require(witness.pop("receipt") == digest(folder / "apple-certificate.json") and
            witness == {k: v for k, v in trial.items() if k != "receipt"}, "cross-platform controls")
    require(apple["cells"] == meta["cells"] and apple["prover"]["theorems"] == meta["prover"]["theorems"]
            and "arm64-apple" in apple["prover"]["version"]
            and all(apple[k] == meta[k] for k in ("lean_sha256", "axioms_sha256", "source_sha256"))
            and all(apple[k]["binary"] != meta[k]["binary"] and apple[k]["exit"] == 0
                    for k in ("engine", "prover")), "Apple silicon replay")
    named = meta["prover"]["theorems"]
    axioms = (folder / "axioms.txt").read_text().splitlines()
    require(len(axioms) == len(set(named)) == trial["theorems"] == 22 and len(named) == 22, "theorems")
    for name, line in zip(named, axioms, strict=True):
        require(line in (f"'{name}' depends on axioms: [propext, Classical.choice, Quot.sound]",
                         f"'{name}' does not depend on any axioms"), name)
    facts = meta["cells"]
    require(len(facts) == 13, "cells")
    seen = {}
    for f in facts:
        cell = book["cells"][f["cell"]-1]
        require(cell["type"] == "code" and f["source_sha256"] == hashlib.sha256(cell["source"].encode()).hexdigest(),
                "cell source")
        record = f.copy()
        record.pop("observed")
        fingerprint = record.pop("fingerprint")
        binary = json.dumps(record, separators=(",", ":"), sort_keys=True).encode()
        require(hashlib.sha256(binary).hexdigest() == fingerprint, "dependency fingerprint")
        require(f["theorem"] in named and all(seen[d["name"]]["fingerprint"] == d["fingerprint"]
                                            for d in f["dependencies"]), "dependency")
        lo, hi = map(Fraction, f["interval"])
        require(lo <= Fraction(f["nominal"]) <= hi and
                math.isclose(f["observed"], float(Fraction(f["nominal"])), abs_tol=1e-13), "calculation")
        seen[f["name"]] = f
    require(seen["reserve"]["interval"] == ["-971/500", "12037/1000"] and
            seen["reserve"]["observed"] == 5.25 and seen["reserve"]["unit"] == "J" and
            [a["cell"] for a in seen["reserve"]["assumptions"]] == [2, 3, 5, 7, 9], "reserve")
    require(trial["false_claim_rejected"] and trial["signed_division"] and trial["corners"] == 64 and
            trial["missing_prover_rejected"] and trial["worst_reserve"] == "-971/500" and
            len(trial["rejections"]) == 11 and len(trial["tampering"]) == 4, "negative controls")
    impacted = ["power", "draw", "energy", "reserve", "fraction"]
    require(trial["changes"] == {"assumption":["supply"]+impacted, "nominal":["supply"]+impacted,
                                 "interval":["supply"]+impacted, "claim":impacted, "expression":impacted,
                                 "thermal":["casing", "margin"], "prose":[]}, "selective invalidation")
    for width in [390, 1350]:
        row = load(folder / f"proof-{width}.json")
        require(row["width"] == width and row["dependent"] == impacted and
                row["notebook"] == meta["source_sha256"] and row["lean"] == trial["proof"] and
                row["certificate"] == trial["receipt"] and row["axioms"] == meta["axioms_sha256"] and
                list(map(float, row["results"])) == [f["observed"] for f in facts], "browser replay")
        for mode in ["candidate", "live", "replay"]:
            checks = (folder / f"{mode}.log").read_text().splitlines()
            for label in ["linked assumptions","stale reload"]:
                require(any(label in s and s.endswith(f"PASS {width}") for s in checks), mode)
    deployed = (folder / "notebook-assets.log").read_text().splitlines()
    require(all(s.startswith("PASS ") for s in deployed[:-1]) and
            any(s.endswith(" https://charlot-lang.dev/notebook/") for s in deployed), "production")
    return data

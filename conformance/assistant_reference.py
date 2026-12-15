"""Verify public study receipts, bounded execution and independent comparisons."""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path

ID = "studio-1a1a2e796b27"
MANIFEST = "f14b7aebe802eaa707c7c00f42c2ffac1aadf6d3907a1324416a28dfbe43577e"
SOURCE = Path(__file__).resolve().parents[1] / "examples/conformance/development/assistant"
LABELS = {
    "assistant.json": "Assistant manifest",
    "assistant-candidate.log": "Candidate runs",
    "assistant-live.log": "Live assistant",
    "assistant-replay.log": "Browser replay",
    "assistant-kernel.log": "Independent notebooks",
    "assistant-site.log": "Runtime fingerprints",
    "assistant-score.json": "Held-out results",
    "assistant-receipts.json": "Cell receipts",
}
INPUTS = {"cases.json", "check.mjs", "verify.py", "holdout.mjs", "holdout.py",
          "run.mjs", "study.mjs", "README.md"} | {f"study-{i}.jmnb" for i in range(5)}


def require(ok, label):
    if not ok:
        raise ValueError("Invalid assistant evidence for " + label)


def same(a, b):
    return len(a) == len(b) and all(math.isclose(x, y, abs_tol=1e-12, rel_tol=1e-10)
                                    for x, y in zip(a, b))


def hash_json(value):
    data = json.dumps(value, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(data.encode()).hexdigest()


def check(base, load, digest):
    folder = base / "evidence" / ID
    manifest = folder / "assistant.json"
    require(manifest.is_file() and digest(manifest) == MANIFEST, "manifest")
    record = load(manifest)
    require("studio-" + record["web"][:12] == ID and
            record["criteria"] == ["J02", "J03", "J04", "J05"], "scope")
    require(len(record["rust"]) == len(record["web"]) == 40, "revisions")
    for root, entries, names in (
        (SOURCE, record["examples"], INPUTS),
        (folder, record["evidence"], LABELS.keys() - {"assistant.json"}),
    ):
        require(set(entries) == names, "files")
        for file, sha in entries.items():
            p = root / file
            require(p.is_file() and digest(p) == sha, file)

    for mode in ("candidate", "live", "replay"):
        checks = (folder / f"assistant-{mode}.log").read_text().splitlines()
        require(len(checks) == 7 and "Study timeout recovered 1350" in checks, "timeout")
        for width in (390, 1350):
            for kind, marker in (("scripts", "notebook and editable Studio rerun"),
                                 ("provenance", "fabricated results and unsupported citation denied"),
                                 ("isolation", "file, URL, source and oversized input denied, cancel and recover")):
                require(sum(x.startswith(f"Study {kind} PASS {width} ") and x.endswith(marker)
                            for x in checks) == 1, mode + kind)
    site = (folder / "assistant-site.log").read_text().splitlines()
    n = len(site) - 1
    require(n >= 76 and site[-1] == f"{n} of {n} matched", "site")
    entries = {}
    for row in site[:-1]:
        status, sha, url = row.split()
        require(status == "PASS" and len(sha) == 64 and url not in entries, "asset")
        entries[url] = sha
    require("https://charlot-lang.dev/studio/" in entries, "Studio")
    require(any("/_astro/study-worker-" in k for k in entries), "worker")
    for key in ("engine", "loader"):
        require(entries[record["urls"][key]] == record[key], key)

    kernel = (folder / "assistant-kernel.log").read_text().splitlines()
    require("WASM " + record["engine"] in kernel and "jmax 0.1.33" in kernel, "execution")
    require("PASS 9 unsupported requests rejected and fresh recovery" in kernel, "refusals")
    cases = load(SOURCE / "cases.json")
    receipts = load(folder / "assistant-receipts.json")
    require(len(cases) == len(receipts) == 5, "cases")
    for i, (case, packet) in enumerate(zip(cases, receipts)):
        r = packet["evidence"]
        require(hash_json(r) == packet["checksum"] and r["kernel"] == record["engine"], "receipt")
        req = r["request"]
        require(req == case["request"] and r["plan"]["assumptions"], "data or assumptions")
        book = SOURCE / f"study-{i}.jmnb"
        require(r["plan"]["notebook"] == load(book), "notebook")
        require(any(x.startswith(f"PASS notebook {i} {digest(book)} ") for x in kernel), "native")
        require(same([x["value"] for x in r["results"]], case["expected"]), "answers")
        cells = r["plan"]["notebook"]["cells"]
        for j, answer in enumerate(r["results"], 2):
            require(answer["unit"] and answer["columns"] and answer["cell"] == j and
                    answer["run_id"] == r["run_id"] and answer["dataset"] == req["dataset"] and
                    answer["cell_sha256"] == hash_json(cells[j-1]["source"]) and
                    answer["prefix_sha256"] == hash_json("".join(c["source"] + "\n" for c in cells[:j])) and
                    answer["data_sha256"] == hash_json([req["dataset"], req["columns"]]) and
                    answer["source_sha256"] == hash_json(r["plan"]["source"]), "provenance")
    study = load(folder / "assistant-score.json")
    require(study["version"] == "study-holdout-v1" and study["rust"] == record["rust"], "benchmark")
    require(study["corpus_sha256"] == "91476e3b338cfc079582a5f7839c61cb94c8ecbeda4c3790cf767ea06302c420",
            "holdout corpus")
    results = study["results"]
    require(len({x["id"] for x in results}) == 56 and Counter(x["outcome"] for x in results) ==
            {"correct": 28, "declined": 20, "correct refusal": 8}, "all outcomes")
    for row in results:
        if row["outcome"] == "correct":
            require(row["units"] == row["actual_units"] and same(row["script"], row["expected"])
                    and same(row["notebook"], row["expected"]), "independent agreement")
        else:
            require(row["reason"] and (row["expected"] is None) == (row["outcome"] == "correct refusal"),
                    "declined or invalid")
    return record

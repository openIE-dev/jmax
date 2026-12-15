"""Summarize independent browser exports of one study with Python 3.11+."""
import argparse
import json
import math
from pathlib import Path
import re
from statistics import median


def check(value, message):
    if not value:
        raise ValueError(message)


def number(value):
    return type(value) in (float, int) and math.isfinite(value) and value >= 0


def sample(row):
    elapsed = row["elapsedMs"]
    check(number(elapsed), "Bad elapsed time")
    for field in ("ms", "bytes", "allocations"):
        total = row["total"][field]
        parts = [node["cost"][field] for node in row["nodes"]] + [row["other"][field]]
        check(all(number(x) and (field == "ms" or type(x) is int) for x in parts + [total]),
              "Bad counter")
        check(abs(total-sum(parts)) < 1e-6, "Exclusive costs do not reconcile")
    check(elapsed + 1e-6 >= row["total"]["ms"], "Elapsed time below total")
    energy = row["energy"]
    kind, joules, source = energy["kind"], energy["joules"], energy["source"]
    check(isinstance(source, str) and source.strip(), "Missing provenance")
    if kind == "estimate":
        watts = energy["watts"]
        check(number(watts) and watts > 0 and (number(joules) and joules == elapsed*watts/1000
              if elapsed else joules is None), "Wrong power estimate")
    elif kind == "external":
        check(number(joules), "Invalid external measurement")
    else:
        check(kind == "unavailable" and joules is None, "Unattributed energy")
    return kind, source, energy.get("watts")


def fingerprint(run):
    check(run["schema"] == "jmax.profile.comparison.v1" and run["document"] in
          ("notebook","studio") and run["cells"] and run["clock"] == "performance.now",
          "Unsupported or empty comparison")
    items, cells = [], set()
    for item in run["cells"]:
        index = item["cell"]
        check(type(index) is int and index > 0 and index not in cells, "Invalid cell or section")
        cells.add(index)
        a, b = item["fresh"], item["repeat"]
        result = a["resultHash"]
        check(result == b["resultHash"] and all(re.fullmatch("[0-9a-f]{64}", digest)
              for digest in [result,item["sourceHash"]]), "Result mismatch or invalid hash")
        items.append((index, item["sourceHash"], result, sample(a), sample(b)))
    return run["kernel"], run["document"], items


def summary(runs):
    baseline = fingerprint(runs[0])
    seen = set()
    for run in runs:
        check(run["id"] and run["id"] not in seen, "Repeated run ID")
        seen.add(run["id"])
        check(baseline == fingerprint(run), "Different kernel, document, source, output or energy basis")
    rows = []
    for i, item in enumerate(runs[0]["cells"]):
        pairs = [run["cells"][i] for run in runs]
        for name in ("fresh", "repeat"):
            readings = [pair[name] for pair in pairs]
            times = [r["elapsedMs"] for r in readings]
            values = [r["energy"]["joules"] for r in readings]
            # A zero clock reading is left-censored. Do not drop it or treat it as zero cost.
            mid = median(times) if min(times) > 0 else None
            rows.append(dict(cell=item["cell"], pass_name=name, samples=len(times),
                below_resolution=times.count(0), median_ms=mid,
                mad_ms=median(abs(t-mid) for t in times) if mid and len(times)>1 else None,
                median_bytes=median(r["total"]["bytes"] for r in readings),
                median_allocations=median(r["total"]["allocations"] for r in readings),
                energy_kind=readings[0]["energy"]["kind"],
                source=readings[0]["energy"]["source"], watts=readings[0]["energy"].get("watts"),
                median_joules=None if None in values else median(values),
                source_sha256=item["sourceHash"], result_sha256=item[name]["resultHash"]))
    return dict(kernel=baseline[0], document=baseline[1], runs=sorted(seen), rows=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profiles", nargs="+", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(summary([json.loads(p.read_text(encoding="utf-8")) for p in args.profiles]),
                         indent=2, allow_nan=False))
    except (OSError, ValueError, TypeError, KeyError, OverflowError) as exc:
        parser.error(str(exc))

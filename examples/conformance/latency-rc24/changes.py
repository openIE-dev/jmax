"""Compare all window identities and keep incoming and outgoing misses separate."""
from collections import Counter
from pathlib import Path
from statistics import median
import json
import sys

base = Path(__file__).resolve().parents[3] / "conformance/evidence"


def index(studies):
    result = {}
    for level, groups in studies.items():
        for study, data in groups.items():
            for row in data["windows"]:
                key = (level, study, *row["window"])
                if key in result or row["passed"] != (row["ratio"] <= 1.30):
                    raise ValueError(key)
                result[key] = row
    if len(result) != 1296:
        raise ValueError("incomplete panel")
    return result


def compare(before, after):
    if before.keys() != after.keys():
        raise ValueError("window mismatch")
    changes = []
    summary = {}
    for level in ("tier0", "tier2"):
        keys = sorted(k for k in before if k[0] == level)
        if len(keys) != 648:
            raise ValueError(level)
        counts = Counter()
        tasks = {}
        for key in keys:
            a, b = before[key], after[key]
            if b["previous"] == a["passed"]:
                raise ValueError(key)
            state = ("unchanged" if b["passed"] else "new") if a["passed"] else (
                "cleared" if b["passed"] else "repeated")
            counts[state] += 1
            if state != "unchanged":
                changes.append(dict(location=list(key), state=state, before=a["ratio"], after=b["ratio"],
                                    worker_ns=b["times"]["shared"], control_ns=b["times"]["pinned"]))
        for task in ("harvest", "projection", "delivery", "variance"):
            selected = [k for k in keys if k[4] == task]
            if len(selected) != 162:
                raise ValueError(task)
            tasks[task] = dict(
                passed=sum(after[k]["passed"] for k in selected),
                worst=max(after[k]["ratio"] for k in selected),
                median_before=median(before[k]["ratio"] for k in selected),
                median_after=median(after[k]["ratio"] for k in selected),
                engine_cpu_ratio=median(after[k]["times"]["shared"]["cpu"] /
                                        before[k]["times"]["shared"]["cpu"] for k in selected))
        summary[level] = dict(passed=counts["unchanged"]+counts["cleared"],
                              cleared=counts["cleared"], repeated=counts["repeated"],
                              new=counts["new"], tasks=tasks)
    return dict(summary=summary, changes=changes)


if __name__ == "__main__":
    def study(name):
        return index(json.loads((base/name/"totals.json").read_bytes())["worker"])
    report = compare(study("stream-rc23"),study("latency-rc24"))
    if sys.argv[1:] == ["--report"]:
        print(json.dumps(report, indent=2, allow_nan=False))
    else:
        if report != json.loads((base/"latency-rc24/changes.json").read_bytes()):
            raise ValueError("transition report")
        for name, r in report["summary"].items():
            print(name, r["passed"], "/648", r["cleared"], "cleared",
                  r["repeated"], "repeated", r["new"], "new")
        if sys.argv[1:] == ["--require-all"] and any(
                r["new"] or r["repeated"] for r in report["summary"].values()):
            raise SystemExit("At least one worker window missed")

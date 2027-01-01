"""Join all four Linux studies by exact window identity. Retain passes and misses."""
import argparse
import csv
import io
import itertools
import json
import math
from pathlib import Path

root = Path(__file__).resolve().parents[3] / "conformance/evidence"
folder = root / "paired-rc19"
columns = ["load", "input", "host", "cycle", "task", "window"]
keys = set(itertools.product(
    ("tier0", "tier2"), ("original", "confirm", "fresh"), ("linux", "linux2"),
    (1, 2, 3), ("harvest", "projection", "delivery", "variance"), range(1, 10)
))


def index(group):
    entries = {}
    for level, panels in group.items():
        for study, data in panels.items():
            for item in data["windows"]:
                key = (level, study, *item["window"])
                value = item["ratio"]
                if key in entries or key not in keys:
                    raise ValueError(f"Duplicate or unexpected window {key}")
                if not math.isfinite(value) or value <= 0 or item["passed"] is not (value <= 1.30):
                    raise ValueError(f"Inconsistent decision at {key}")
                entries[key] = value
    if entries.keys() != keys:
        raise ValueError("Incomplete study")
    return entries


def render(previous, studies):
    panels = [index(previous)] + [index(studies[k]) for k in ("experiment", "local20", "panels")]
    text = io.StringIO()
    writer = csv.writer(text, lineterminator="\n")
    writer.writerow(columns + ["rc18", "rc19_paired", "rc20_local", "rc21_local",
                               "miss_count", "rc20_to_21"])
    for key in sorted(keys):
        ratios = [panel[key] for panel in panels]
        misses = [v > 1.30 for v in ratios]
        old, current = misses[-2:]
        state = (("passed", "new"), ("cleared", "repeated"))[old][current]
        writer.writerow([*key, *ratios, sum(misses), state])
    return text.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", action="store_true")
    args = parser.parse_args()
    earlier = json.loads((root / "fair-rc18/totals.json").read_text())
    current = json.loads((folder / "totals.json").read_text())
    output = render(earlier["panels"], current)
    if args.report:
        print(output, end="")
    elif output.encode() != (folder / "history.csv").read_bytes():
        raise SystemExit("Window history does not match the saved decisions")
    else:
        print("PASS 1296 identities across four scheduling studies")

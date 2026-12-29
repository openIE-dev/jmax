"""Compile a numeric schedule to a portable JMax notebook without executing CSV text."""

import csv
import json
from pathlib import Path
import sys


def notebook(rows):
    if not 1 <= len(rows) <= 8640 or any(
        len(row) != 3 or any(type(x) is not int or x not in (0, 1) for x in row)
        for row in rows
    ):
        raise ValueError("Expected 1 to 8640 rows of three binary flags")
    template = json.loads(Path(__file__).with_name("paired.jmnb").read_text())
    code = template["cells"][1]
    bindings = [f"let n = {len(rows)}.0"]
    for key, col in zip("xyk", zip(*rows)):
        bindings.append(f"let {key} = " + json.dumps(col, separators=(",", ":")))
    code["source"] = "\n".join(bindings + code["source"].splitlines()[4:])
    template["cells"][0]["source"] = (
        "# Paired service evidence\nImported schedule of "
        + str(len(rows))
        + " due tasks. Output order is baseline and managed delivery fractions, comparable count, "
        "wins, losses, and conservative lower and upper bounds on the difference. "
        "Missing comparisons may change the result in either direction. These are identification bounds, not confidence intervals."
    )
    return template


def load(path):
    with Path(path).open() as f:
        return [[int(v) for v in row] for row in csv.reader(f)]


if __name__ == "__main__":
    print(json.dumps(notebook(load(sys.argv[1])), indent=2))

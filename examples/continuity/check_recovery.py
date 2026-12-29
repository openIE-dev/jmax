"""Compare the notebook output and every plotted point with exact arithmetic."""
from fractions import Fraction
from pathlib import Path
import json
import math
import subprocess
import sys
import tempfile

from recovery import notebook


def expected(rows):
    times = sorted(set(t for t, _ in rows))
    x, y, area = [0], [Fraction(1)], Fraction(0)
    for t in times:
        area += (t - x[-1]) * y[-1]
        risk = sum(time >= t for time, _ in rows)
        events = sum(time == t and restored for time, restored in rows)
        x.extend([t, t])
        y.extend([y[-1], y[-1] * Fraction(risk - events, risk)])
    restored = sum(event for _, event in rows)
    return [times[-1], y[-1], area, restored, len(rows) - restored], x, y


cases = [
    [(4, 1), (6, 0), (2, 0), (2, 1)],
    [(2, 0)] * 8,
    [(0, 1), (0, 1), (3, 1)],
    [(0, 0)],
    [(1, 1)],
    [(i % 47, int(i % 3 != 2)) for i in range(8640)],
]
for invalid in ([], [["-1", "0"]], [["inf", "1"]], [["NaN", "0"]],
                [["3", "2"]], [["4"]], [["5", "1", "0"]]):
    try:
        notebook(invalid)
    except ValueError:
        continue
    raise AssertionError(invalid)
with tempfile.TemporaryDirectory() as d:
    path = Path(d) / "check.jmnb"
    for rows in cases:
        path.write_text(json.dumps(notebook([[str(t), str(e)] for t, e in rows])))
        output = json.loads(subprocess.check_output(
            [sys.argv[1], "notebook", path, "--fresh", "--json"], text=True, timeout=90))
        observed = [output["result"]["numeric"], *output["figures"][0]["data"]]
        assert len(observed) == 3
        for a, b in zip(observed, expected(rows)):
            assert len(a) == len(b) and all(
                math.isclose(i, float(j), rel_tol=1e-12, abs_tol=1e-12)
                for i, j in zip(a, b)
            ), (a, b)
        print("PASS", len(rows), observed[0])

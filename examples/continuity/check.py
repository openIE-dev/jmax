"""Cross-check the actual installed notebook kernel and independent reference languages."""

from pathlib import Path
import json, sys, tempfile, subprocess
from study import notebook


def run(*args):
    return subprocess.check_output(args, text=True, timeout=100).strip()


exe = Path(sys.argv[1]).resolve()
cases = [
    [[1, 1, 1]],
    [[0, 0, 0]],
    [[0, 1, 1], [1, 0, 1], [0, 0, 0]],
    [[1, 0, 0], [0, 1, 0], [1, 1, 1], [0, 1, 1]],
    [[1, 0, 1]] * 32,
    [[0, 1, 1]] * 32,
    [[i % 2, i % 3 == 0 and 1 or 0, int(i % 5 != 0)] for i in range(289)],
    [[int(i % 11 != 0), int(i % 32 != 0), int(i % 37 != 0)] for i in range(8640)],
]
for bad in ([], [[1, 2, 0]], [[1, 0]], [["1", 0, 0]], [[0, 1, 1]] * 8641):
    try:
        notebook(bad)
    except ValueError:
        continue
    raise AssertionError(bad[:1])
with tempfile.TemporaryDirectory() as root:
    p = Path(root) / "study.jmnb"
    c = Path(root) / "trace.csv"
    for i, rows in enumerate(cases):
        p.write_text(json.dumps(notebook(rows)))
        c.write_text("".join(",".join(map(str, r)) + "\n" for r in rows))
        j = json.loads(run(exe, "notebook", p, "--fresh", "--json"))["result"][
            "numeric"
        ]
        jl = run("julia", "--startup-file=no", "compare.jl", c)
        m = run(
            "octave-cli",
            "-qf",
            "--no-history",
            "--eval",
            f"fprintf('%.17g,', compare('{c}'));",
        )
        for r in (jl, m):
            a = list(map(float, r.rstrip(",").split(",")))
            assert len(j) == len(a) == 7 and all(
                abs(x - y) <= 1e-12 for x, y in zip(a, j)
            ), (i, a, j)
        print("PASS", i, len(rows), j, flush=True)

"""Linux regression and peak RSS check for JMax iteration. Python 3.11+."""
import json
from pathlib import Path
import platform
import subprocess
import sys
import tempfile

binary = Path(sys.argv[1]).resolve()
if sys.platform != "linux":
    raise SystemExit("Run on Linux. The check uses GNU time and peak RSS in KiB.")
print(subprocess.check_output([binary, "--version"], text=True).strip(), platform.machine())
# Capture the process peak directly. Do not sum high water marks from earlier trials.
def measure(source, expected, *, failure=False):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / 'case.jm'
        path.write_text(source + '\n')
        rss = Path(tmp) / 'peak.txt'
        # Have GNU time launch the child. A direct Python fork can include
        # the parent interpreter's larger memory footprint before exec.
        proc = subprocess.run(['/usr/bin/time', '-q', '-f', '%M', '-o', rss,
                               binary, 'run', path], capture_output=True, timeout=30, text=True)
        if failure:
            assert proc.returncode > 0 and not proc.stdout and expected in proc.stderr, (source, proc.stderr)
        else:
            assert proc.returncode == 0 and json.loads(proc.stdout) == expected, (source, proc.stdout, proc.stderr)
        return int(rss.read_text())

programs = [
    ("let total = 0\nfor i in [1..=4]:\n  total += i\ntotal", 10),
    ("let i = 0\nwhile i < 4:\n  i += 1\ni", 4),
    ("let t = 0.0\nfor x in [1.0,2.0,3.0]:\n  t += x\nt", 6),
    ("let bias = 2\n[x + bias for x in [1..=4]]", [3,4,5,6]),
]
for body, answer in programs:
    measure(body, answer)
    measure('fn main() -> float:\n  ' + body.replace('\n','\n  '), answer)
print("PASS 4 loop regressions in functions and at top level")
measure("let n = 0\nwhile n >= 0:\n  n += 1\nn", "Iteration budget exceeded", failure=True)
measure("sum(i for i in 0..9 step 0)", "Range step cannot be zero", failure=True)
print("PASS runaway loop and zero stride rejected without partial output")

def cases(n):
    expected = n*(n+1)//2
    return {
        "generator":(f"sum(x for x in 1..={n})",expected),
        "iterator":(f"let s = 0\nfor i in 1..={n}:\n  s += i\ns",expected),
        "comprehension":(f"[i for i in 1..={n} if i % 100000 == 0]",list(range(100000,n+1,100000))),
    }
# 4 MiB is below the 8,000,000 bytes needed for even a packed i64 input.
small = {name:measure(*case) for name,case in cases(1000).items()}
for name,case in cases(1_000_000).items():
    peak = measure(*case)
    growth = peak - small[name]
    assert growth < 4096, (name, small[name], peak)
    print(f"PASS {name} 1000000 terms. Peak RSS {small[name]} -> {peak} KiB (1000 vs 1000000).")

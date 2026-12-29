"""Score numerical results only. Human review and participation are separate."""
import csv
import hashlib
import json
import math
from pathlib import Path
import statistics
import subprocess
import sys

def check(engine, book):
    raw = Path(__file__).resolve().parent.parent/"scientist"/"readings.csv"
    with raw.open(newline="") as f:
        rows = list(csv.DictReader(f))
    groups = [[float(r["energy_j"]) for r in rows if r["mode"]==mode and r["quality"]=="valid"]
              for mode in ("standard","economy")]
    expected = [x for group in groups for x in (len(group), statistics.mean(group), statistics.stdev(group))]
    expected.append(100*(expected[4]-expected[1])/expected[1])
    output = subprocess.check_output([engine,"notebook",book,"--fresh","--json"],text=True,timeout=30)
    cells = [json.loads(line) for line in output.splitlines()]
    if not cells or not all(c["ok"] for c in cells):
        raise ValueError("Unsuccessful cell")
    result = cells[-1]["result"]["numeric"]
    if type(result) != list or len(result)!=7 or not all(type(x) in (int,float) and
            math.isclose(x,y,abs_tol=1e-9,rel_tol=1e-9) for x,y in zip(result,expected)):
        raise ValueError("Check group order, exclusions, sample deviations and sign")
    sha = lambda file: hashlib.sha256(file.read_bytes()).hexdigest()
    return dict(raw=sha(raw), engine=sha(engine),book=sha(book), expected=expected, observed=result)

if __name__=="__main__":
    print(json.dumps(check(*(Path(p).resolve() for p in sys.argv[1:])),indent=2))

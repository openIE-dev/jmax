"""Independent convergence audit of the generated JMax notebook."""
from pathlib import Path
from hashlib import sha256
import json
import math
import subprocess
import sys
from generate import generate

if not __debug__:
    raise SystemExit("Enable assertions for verification.")
binary = Path(sys.argv[1]).resolve()
book = Path(__file__).with_name("convergence.jmnb")
shared = book.with_name("shared.jmnb")
assert shared.read_bytes() == generate(True).encode()
assert book.read_bytes() == generate().encode()
for name, file in [("JMax", binary), ("Notebook", book), ("Shared", shared), ("Reference", Path(__file__)),
                   ("Generator", Path(__file__).with_name("generate.py"))]:
    print(name, "SHA256", sha256(file.read_bytes()).hexdigest())

def check(problem, n, row):
    assert row["ok"] and row["independent"] and len(row["figures"])==1
    size, err, center = row["result"]["numeric"]
    grid, values = row["figures"][0]["data"]
    assert size == n and len(values) == n+1 and grid == [i/n for i in range(n+1)]
    assert center == values[n//2]
    wall = 20.0 if problem=="heat" else 0.0
    assert values[0] == values[-1] == wall, "boundary mismatch"
    errors, residuals = [], []
    for i in range(1,n):
        x, y = grid[i], values[i]
        minus_lap = n*n*(2*y-values[i-1]-values[i+1])
        if problem=="heat":
            exact = 20+10*math.sin(math.pi*x)
            residual = 2*minus_lap-20*math.pi**2*math.sin(math.pi*x)
        elif problem=="wave":
            exact = math.sin(math.pi*x)
            residual = minus_lap-4*y-(math.pi**2-4)*exact
        else:
            exact = x*(1-x)*(1+x-x*x)
            residual = 0.01*minus_lap-0.12*x*(1-x)
        errors.append((y-exact)**2)
        residuals.append(abs(residual))
    actual = math.sqrt(math.fsum(errors)/n)
    assert 0 < actual and abs(actual-err) < 1e-12
    assert max(residuals) < 1e-9
    return actual,max(residuals)

def audit(rows,mode):
    assert len(rows)==12
    for k,problem in enumerate(("heat","wave","flow")):
        last=None
        for j,n in enumerate((4,8,16,32)):
            row=rows[k*4+j]
            assert row["cell"]==3+5*k+j
            error,residual=check(problem,n,row)
            order=math.log2(last/error) if last else None
            if last:
                assert 1.9 < order < 2.2, (problem,n,order)
            last=error
            print("GRID",mode,problem,n,error,residual,order)
        assert last < (0.006,0.001,0.0002)[k]
    bad=json.loads(json.dumps(rows[0]))
    bad["figures"][0]["data"][1][0]+=1
    try:
        check("heat",4,bad)
    except AssertionError as exc:
        assert str(exc)=="boundary mismatch"
    else:
        raise AssertionError("incorrect boundary accepted")
    print("PASS",mode,"12 grids, 24 endpoints, 9 orders and altered endpoint rejected")

for mode in ("fresh","incremental"):
    cmd=[binary,"notebook",book,"--json"]
    if mode=="fresh":
        cmd.append("--fresh")
    data=subprocess.check_output(cmd,timeout=60)
    independent = [json.loads(row) for row in data.splitlines()]
    audit(independent,mode)
    cmd[2] = shared
    linked = [json.loads(row) for row in subprocess.check_output(cmd,timeout=90).splitlines()]
    assert len(linked) == 15
    for k in range(3):
        errors = []
        for j in range(4):
            row, example = linked[k*5+j], independent[k*4+j]
            assert row["ok"] and not row["independent"]
            assert row["result"]["numeric"] == example["result"]["numeric"]
            assert row["figures"][0]["data"] == example["figures"][0]["data"]
            errors.append(row["result"]["numeric"][1])
        summary = linked[k*5+4]["result"]["numeric"]
        assert summary[:4] == errors and len(summary) == 7
        for j,rate in enumerate(summary[4:]):
            assert abs(rate - math.log2(errors[j]/errors[j+1])) < 1e-12
    print("PASS",mode,"15 shared cells, 12 matching fields and 9 recomputed orders")

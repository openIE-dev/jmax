"""Compare observed numbers and shapes for every independent kernel and reference."""
import csv
import hashlib
import json
import math
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
controls = (here.parents[2]/"conformance/evidence/inventory-v1/controls.json").read_bytes()
if hashlib.sha256(controls).hexdigest() != "dd7f66ba1825800d37c75e527fee9ed98eb02ffa32bff419bd99e0506e01bbdb":
    raise ValueError("Numerical inputs changed")
cases = {**json.loads(controls), **json.loads((here/'cases.json').read_text())}
if len(cases) != 124:
    raise ValueError("Invalid case count")


def read_table(lines):
    result = {}
    for line in lines:
        if '\t' not in line:
            continue
        key, raw = line.split('\t', 1)
        if key not in cases:
            continue
        n, m, *data = raw.split()
        n, m, data = int(n), int(m), list(map(float, data))
        if key in result or min(n,m) < 1 or len(data) != n*m:
            raise ValueError(key)
        result[key] = (data[0] if len(data)==1 else data if min(n,m)==1
                       else [data[i::n] for i in range(n)])
    return result


def error(a,b):
    if type(a) is list and type(b) is list and len(a)==len(b):
        return max(error(x,y) for x,y in zip(a,b))
    if type(a) in (int,float) and type(b) in (int,float) and math.isfinite(a) and math.isfinite(b):
        return abs(a-b)
    return math.inf


def evaluate(records, save=False):
    required = {"native","browser","Julia","R","Octave","installed"}
    if not required <= records.keys() or records.keys()-required-{'MATLAB'}:
        raise ValueError("Unexpected or missing engines")
    for k,v in records.items():
        if v.keys() != cases.keys():
            raise ValueError((k,cases.keys() ^ v.keys()))
    good = {}
    rows = []
    for k,case in cases.items():
        tol = case.get('atol',1e-12)
        values = {engine: (error(case['expected'],data[k]) <= tol)
                  for engine,data in records.items()}
        # Check directly as well. Both passing a shared midpoint can mask a disagreement.
        peak = max(error(records[j][k], records[r][k])
                   for j in ('native','browser')
                   for r in records.keys()-{'native','browser','installed'})
        good[k] = all(v for e,v in values.items() if e!='installed') and peak <= tol
        rows.append([k,tol,*['pass' if v else 'miss' for v in values.values()],peak])
    for i,k in enumerate(records):
        misses = [row[0] for row in rows if row[i+2] != 'pass']
        print(k,len(rows)-len(misses),'of',len(rows),misses)
    print('Pending checks', [k for k,v in good.items() if not v])
    if not all(good.values()):
        raise ValueError("Numerical mismatch")
    if not save:
        return
    with (here/'comparison.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['Input','Tolerance',*records,'Largest absolute difference against references'])
        w.writerows(rows)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    for engine in ('native','browser','installed','Julia','R','Octave','MATLAB'):
        parser.add_argument('--'+engine, type=Path)
    parser.add_argument('--save',action='store_true')
    opts = parser.parse_args()
    path = here/'observed.json'
    records = json.loads(path.read_text())
    for key, file in vars(opts).items():
        if key == 'save' or not file:
            continue
        if key in ('native','browser','installed'):
            values = json.loads(file.read_text())
            records[key] = {k: ({"error":"No numeric result"} if type(v)==dict else v)
                            for k,v in values.items()}
        else:
            records[key] = read_table(file.read_text().splitlines())
    evaluate(records,opts.save)
    if opts.save:
        path.write_text(json.dumps(records,indent=1,allow_nan=False)+'\n')

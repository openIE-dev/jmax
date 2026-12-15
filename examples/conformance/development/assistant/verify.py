"""Recompute measurements and check fresh JMax notebook runs."""
import hashlib
import json
import math
from pathlib import Path
import statistics
import subprocess
import sys


def equal(a,b):
    if a!=b:
        raise ValueError(f"Mismatch {a!r} vs {b!r}")


def solve(i,req):
    a,*rest=[c['values'] for c in req['columns']]
    if i in (0,4):
        return [sum(v*w for v,w in zip(a,rest[0],strict=True))/1000]
    if i==1:
        return [min(a)+100,statistics.mean(a)+100,max(a)+100]
    if i==2:
        return [100*sum(rest[0])/sum(a),sum(rest[1])/1000/sum(rest[0])]
    return [statistics.mean(a)/1000,statistics.median(a)/1000,(max(a)-min(a))/1000]


def verify(cli,files):
    records=json.loads(Path('cases.json').read_text())
    equal(len(records),5)
    for i,case in enumerate(records):
        expected=solve(i,case['request'])
        equal(expected,case['expected'])
        path=Path(f'study-{i}.jmnb')
        book=json.loads(path.read_text())
        for f in files:
            receipt=json.loads(Path(f).read_text())[i]['evidence']
            equal(receipt['request'],case['request'])
            equal(receipt['plan']['notebook'],book)
            equal([c['unit'] for c in receipt['results']],[['J'],['dB']*3,['%','J/delivery'],['V']*3,['J']][i])
        rows=[json.loads(x) for x in subprocess.check_output(
            [cli,'notebook',str(path),'--fresh','--json'],text=True).splitlines() if x]
        derived=[r for r in rows if r['cell']>1]
        equal(len(derived),len(expected))
        for j,(row,want) in enumerate(zip(derived,expected,strict=True),2):
            equal(row['cell'],j)
            equal(row['ok'],True)
            equal(math.isclose(row['result']['numeric'],want,rel_tol=1e-12,abs_tol=1e-13),True)
        print('PASS notebook',i,hashlib.sha256(path.read_bytes()).hexdigest(),expected)


if __name__=='__main__':
    verify(sys.argv[1],sys.argv[2:])

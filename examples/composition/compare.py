"""Compare a captured JMax profile directory with two Julia packages."""
from pathlib import Path
import csv
import json
import os
from statistics import median
import subprocess
import sys

HERE = Path(__file__).resolve().parent
CASES = [k+"_"+f for k in ('dd','df','fd') for f in ('slope','value')]

def compare(case, jmax, julia):
    if not __debug__:
        raise RuntimeError('Enable Python assertions')
    key, field = case.split('_')
    signed = {'dd':1.0, 'df':1.625, 'fd':-0.875}
    expected = signed[key] if field=='slope' else 295.0
    all_rows = list(csv.reader(julia.splitlines()))
    version, arch, name, left, right, missing, ambiguous = all_rows[0]
    assert (name,missing,ambiguous) == (case,'missing','ambiguous')
    assert [left,right] == ['Dual' if t=='d' else 'Float64' for t in key]
    rows = all_rows[1:]
    assert len(rows) == 32
    assert all(len(row)==4 and float(row[0]) == expected for row in rows)
    types = ['dual__Dual' if t=='d' else 'f64' for t in key]
    functions = {f['symbol']:f for f in jmax['functions']}
    entry, = functions['main']['calls']
    assert entry.startswith('grid__net$') and functions[entry]['parameters'] == types
    assert jmax['stable'] and jmax['scalar'] == expected
    assert len(jmax['warm']) == 31
    keys = ['ns', 'allocations', 'bytes']
    def stats(runs):
        assert len(runs)==32
        assert all(len(row)==3 and all(isinstance(x,int) and x>=0 for x in row) for row in runs)
        return [*runs[0], *[median(v) for v in zip(*runs[1:])]]
    cold = [jmax['compile'][k]+jmax['first'][k] for k in keys]
    bench = [cold]+[[r[k] for k in keys] for r in jmax['warm']]
    return [[case,expected,'JMax',*stats(bench)],
            [case,expected,'Julia',*stats([list(map(int,r[1:])) for r in rows])]]

if __name__ == '__main__':
    profiles, output = (Path(v).resolve() for v in sys.argv[1:3])
    output.mkdir()
    rows = []
    for case in CASES:
        raw = output/(case+'.csv')
        subprocess.run([os.environ.get('JULIA','julia'),'--startup-file=no','--compiled-modules=no',
                        HERE/'julia/compare.jl',case,raw],check=True,
                       env=dict(os.environ, JULIA_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'))
        rows.extend(compare(case,json.loads((profiles/(case+'.json')).read_bytes()),raw.read_text()))
    with (output/'summary.csv').open('w',newline='') as stream:
        w = csv.writer(stream,lineterminator='\n')
        w.writerow(['case','answer','runtime','cold_ns','cold_allocations','cold_bytes',
                    'warm_ns','warm_allocations','warm_bytes'])
        w.writerows(rows)
    print('PASS all six dispatch and allocation comparisons')

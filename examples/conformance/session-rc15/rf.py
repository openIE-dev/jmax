"""Recompute the three-point engineering tolerance study from both exports."""
from pathlib import Path
import csv, json, math

def evaluate(root):
    a=json.loads((root/'jmax-rf.json').read_text())
    with (root/'rf.csv').open() as stream:
        b=[{key:float(value) for key,value in row.items()} for row in csv.DictReader(stream)]
    fields={'ohms','low_hz','high_hz','bandwidth_hz','min_gamma'}
    for group in (a,b):
        if [r['ohms'] for r in group]!=[14.5,15,15.5]:raise ValueError('tolerance inputs')
        if min(group,key=lambda r:r['min_gamma'])['ohms']!=15:raise ValueError('nominal match')
        for row in group:
            if (set(row)!=fields or not all(math.isfinite(x) for x in row.values())
                or not 95e6<row['low_hz']<100e6<row['high_hz']<105e6
                or not math.isclose(row['high_hz']-row['low_hz'],row['bandwidth_hz'],abs_tol=.001,rel_tol=0)
                or not 0<=row['min_gamma']<.01):
                raise ValueError('malformed response')
    output={}
    for key in sorted(fields-{'ohms'}):
        bound=.001 if key.endswith('_hz') else 1e-10
        delta=max(abs(x[key]-y[key]) for x,y in zip(a,b))
        if delta>bound:raise ValueError(key)
        output[key]={'maximum_difference':delta}
        for label,rows in [('jmax',a),('matlab',b)]:
            values=[r[key] for r in rows]
            output[key][label]=dict(low=min(values),nominal=values[1],high=max(values))
    return output

if __name__=='__main__':
    import sys
    print(json.dumps(evaluate(Path(sys.argv[1])),indent=2,allow_nan=False))

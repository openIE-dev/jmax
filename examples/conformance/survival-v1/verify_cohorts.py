"""Compare 32 censored cohorts and 15 Gaussian probabilities to the R replay."""
import json
from pathlib import Path
import math
import sys

here = Path(__file__).resolve().parent
path = here/'cohort-results.json'
if len(sys.argv) == 4:
    data = dict(native=json.loads(Path(sys.argv[1]).read_text()),
                browser=json.loads(Path(sys.argv[2]).read_text()), R={})
    for line in Path(sys.argv[3]).read_text().splitlines():
        k, *v = line.split()
        if k in data['R']:
            raise ValueError(k)
        data['R'][k] = list(map(float,v)) if k.startswith('cohort') else float(v[0])
else:
    data = json.loads(path.read_text())
keys = {f'cohort{i}' for i in range(32)} | {f'z{i}' for i in range(15)}
for engine in ('native','browser','R'):
    if keys != data[engine].keys():
        raise ValueError(engine)
for engine in ('native','browser'):
    maximum = [0.,0.]
    for k,y in data['R'].items():
        x = data[engine][k]
        if k.startswith('cohort'):
            if len(x)!=3 or len(y)!=3:
                raise ValueError(k)
            errors = [abs(a-b) for a,b in zip(x,y)]
            i=0
        else:
            errors = [abs(x/y-1)]
            i=1
        if not all(math.isfinite(e) and e<=1e-12 for e in errors):
            raise ValueError((k,engine,x,y))
        maximum[i] = max(maximum[i],max(errors))
    print(engine, 'max absolute cohort error and relative tail error', maximum)
if len(sys.argv)==4:
    path.write_text(json.dumps(data, indent=1,allow_nan=False)+'\n')

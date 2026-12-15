"""Read shared fixtures with JMax 0.1.20 and compare the joined columns with base R."""
import csv, json, subprocess, sys, tempfile
from pathlib import Path
exe = sys.argv[1]
def data(file):
    return 'read_csv('+json.dumps(Path(file+'.csv').read_text().strip())+')'
prefix = 'let raw = '+data('readings')+'\nlet sites = '+data('stations')+'\n'
with tempfile.TemporaryDirectory() as tmp:
    fn=Path(tmp)/'stations.jmnb'
    fn.write_text(json.dumps(dict(schema='jmax.notebook.v1',cells=[dict(type='code',source=prefix+'join_on(raw, sites, "station", "left")')])))
    rows=json.loads(subprocess.check_output([exe,'notebook',str(fn),'--fresh','--json'],text=True))['result']
version = subprocess.check_output([exe,'--version'],text=True).strip()
if version != 'jmax 0.1.20':
    raise ValueError('expected JMax 0.1.20')
print(version)
lines=Path('reference.txt').read_text().splitlines()
expected=list(csv.DictReader(lines[3:lines.index('sample,station,window')]))
if len(expected)!=8 or sorted(f['name'] for f in rows['columns'])!=sorted(expected[0]):
    raise ValueError('unexpected join cardinality or columns')
for field in rows['columns']:
    key=field['name']
    want=[None if r[key]=='NA' else float(r[key]) if key in ('sample','mw') else r[key] for r in expected]
    kind = 'float' if key in ('sample','mw') else 'text'
    if field['values']!=want or field['kind']!=kind or field['missing']!=want.count(None):
        raise ValueError((key,field['values'],want))
    print('PASS left join',key,field['kind'],field['values'])
print('Remaining comparisons require ordered factor levels, dates, grouped windows and a pivot.')

"""Compare JMax 0.1.25 with Julia and GNU Octave. Uses only Python 3.11+."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent

def check(condition, why):
    if not condition:
        raise ValueError(why)

def references():
    result = {}
    engines = []
    for row in (ROOT/'updates.txt').read_text().splitlines():
        if row.startswith(('Julia ', 'GNU Octave ')):
            engines.append(row)
            continue
        name, raw = row.split()
        values = list(map(int,raw.split(',')))
        if name in result:
            check(result[name] == values, name+' disagrees between engines')
        result[name] = values
    check(engines == ['Julia 1.11.9','GNU Octave 11.1.0'], 'reference versions')
    check(result['snapshot'] != result['live'], 'missing iteration distinction')
    return result

def scripts():
    start = "let a = [1,9,7,4]\na[[0,0,-1]] = [10,20,30]\n"
    loops = """let a = [1,2,3]
let seen = [0,0,0]
let i = 0
for x in SOURCE:
  seen[i] = x
  if x == 1:
    a[1] = 8
  i += 1
[seen[0],seen[1],seen[2],a[0],a[1],a[2]]"""
    return {
        'copies':"""let a = [1,2,3,4]
let b = a
let c = a[1:4]
b[1] = 9
c[1] = 7
[a[0],a[1],a[2],a[3],b[0],b[1],b[2],b[3],c[0],c[1],c[2]]""",
        'alias':"""let a = [1,2,3,4]
let b = view(a)
let c = copy(a)
let v = view(a[1:4])
b[1] = 9
v[1] = 7
[a[0],a[1],a[2],a[3],b[0],b[1],b[2],b[3],c[0],c[1],c[2],c[3],v[0],v[1],v[2]]""",
        'repeated':start+'a',
        'overlap':start+'a[1:4] = a[0:3]\na',
        'repeated_view':"""let a = [1,2,3]
let window = view(a[[0,0,2]])
window[0] = 9
[a[0],a[1],a[2],window[0],window[1],window[2]]""",
        'slab':"""let a = reshape(linspace(1,8,8),[2,2,2])
let slab = view(a[:,1,:])
slab[:,0] = [9,8]
a[1,0,1] = 42
flatten(a)""",
        'live':loops.replace('SOURCE','live(a)'),
        'snapshot':loops.replace('SOURCE','a'),
        'repair':(ROOT/'repair.jm').read_text()
    }

BAD = ['a[-4] = 9','a[3] = 9','a[1.5] = 9','a[0:3:0] = 8',
       'a[0] = [7]','a[0:2] = [7]','a[[0,3]] = [8,9]','a.field = 1',
       'a[0][1] = 1','a[1,0] = 2','let v = view(a)\na = [3,2,1]',
       'for i in 0..2:\n  a[i+2] = 8']
INVALID = ['let a = [1,2,3]\n'+line+'\n[1]' for line in BAD]
FUNCTION = """fn update(first: int) -> float:
  let mut x = [1,2,3]
  x[0] = first
  x[0]
update(9)"""

def validate(rows):
    reference = references()
    check(set(rows) == set(scripts()), 'case inventory')
    for key,row in rows.items():
        if key != 'repair':
            check(row['result']['numeric'] == reference[key], key+' differs from reference')
            continue
        fields = {x['name']:x['array'] for x in row['variables'] if 'array' in x}
        for field in ('power','original','second','corrected','delta'):
            expected = reference['corrected' if field=='power' else field]
            check(fields[field]['values'] == expected,field+' values')
            check(fields[field]['shape'] == ([4] if field=='second' else [2,4]),field+' shape')
        check(row['result']['array'] == fields['corrected'], 'receiver result')

def replay(exe):
    command = str(exe.resolve())
    check(subprocess.check_output([command,'--version'],text=True).strip()=='jmax 0.1.25','expected 0.1.25')
    rows = {}
    with TemporaryDirectory() as tmp:
        file = Path(tmp)/'check.jmnb'
        for case,src in scripts().items():
            file.write_text(json.dumps({'schema':'jmax.notebook.v1','cells':[{'type':'code','source':src}]}))
            for flags in ([],['--fresh']):
                row = json.loads(subprocess.check_output([command,'notebook',str(file),'--json',*flags],text=True))
                got = {k:row[k] for k in ('result','variables')}
                check(rows.setdefault(case,got) == got,case+' fresh disagreement')
        validate(rows)
        file = file.with_suffix('.jm')
        for src in INVALID:
            file.write_text(src)
            run = subprocess.run([command,'run',str(file)],capture_output=True,text=True)
            check(run.returncode>0 and 'error:' in run.stderr.lower() and not run.stdout.strip() and 'panicked' not in run.stderr,src)
        for line,expected in [('x[0] = first',9),('x[0] += first',10),('x[0:2] = [8,9]',8)]:
            file.write_text(FUNCTION.replace('x[0] = first',line))
            check(float(subprocess.check_output([command,'run',str(file)],text=True))==expected,line)
    return rows

if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('exe',type=Path)
    parser.add_argument('--save',type=Path)
    args=parser.parse_args()
    reports=replay(args.exe)
    if args.save:
        args.save.write_text(json.dumps(reports,allow_nan=False,separators=(',',':'))+'\n')
    print('PASS 9 mutation studies, 12 invalid writes, 3 function updates',hashlib.sha256(args.exe.read_bytes()).hexdigest())

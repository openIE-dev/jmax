"""Compare the typed path against the last published JSON path."""
import json,hashlib,sys,tempfile,subprocess,random
from pathlib import Path
if not __debug__:raise ValueError('enable assertions')
old,new=[Path(x).resolve() for x in sys.argv[1:]]
assert subprocess.check_output([old,'--version']).strip()==b'jmax 0.1.34-rc.11'
assert subprocess.check_output([new,'--version']).strip()==b'jmax 0.1.34-rc.12'
rng=random.Random(49)
cases=[['let a = [1,2,3]', 'plot line a','mean(a)'],['let a = 2','let b = a*3','a+b'],['1/3','2/7','sqrt(2.0)']]
cases+=[[repr(rng.random()*10**rng.randint(-12,12)) for _ in range(5)] for _ in range(24)]
def digest(b):return hashlib.sha256(b).hexdigest()
results=[]
with tempfile.TemporaryDirectory() as d:
    for i,src in enumerate(cases):
        doc=json.dumps(dict(schema='jmax.notebook.v1',cells=[dict(type='code',source=s) for s in src])).encode()
        Path(d,'case.jmnb').write_bytes(doc)
        for flags in [[],['--fresh']]:
            def run(engine):
                raw=subprocess.check_output([engine,'notebook','case.jmnb','--json',*flags],cwd=d,timeout=30)
                rows=[json.loads(line) for line in raw.splitlines()]
                assert len(rows)==len(src) and all(x['ok'] for x in rows),i
                return raw
            a,b=map(run,[old,new])
            assert a==b,(i,flags)
            if i==0:
                rows=[json.loads(line) for line in b.splitlines()]
                assert [len(row['figures']) for row in rows]==[0,1,0]
            results.append([digest(doc),bool(flags),digest(b)])
print(json.dumps(dict(old=digest(old.read_bytes()),binary=digest(new.read_bytes()),cases=results),indent=2))

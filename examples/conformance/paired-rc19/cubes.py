"""Compare literal cubes across range sizes, signs and exponents."""
import hashlib,json,math,subprocess,tempfile
from pathlib import Path
from json_limits import exe

old=Path('jmax20').resolve()
assert hashlib.sha256(old.read_bytes()).hexdigest()=='a2e746e77ebeaacc481c2dcda7447d64e6fce731824ca942173f49000de84160'

def run(program,sources):
    with tempfile.TemporaryDirectory() as cwd:
        data=b''.join((json.dumps(dict(op='replace',source=s),separators=(',',':'))+'\n').encode() for s in sources)
        p=subprocess.run([program,'--isolate','--stream','--','session','--json'],input=data,
                         capture_output=True,timeout=45,check=True,cwd=cwd,env={'HOME':cwd,'LANG':'C','PATH':''})
        rows=list(map(json.loads,p.stdout.splitlines()))
        assert not p.stderr and len(rows)==len(sources)
        assert all(r['ok'] and not r['result']['truncated'] for r in rows)
        return [r['result']['numeric'] for r in rows]


def compare():
    tests={}
    for n in (1,31,127,128,129,255,256,257,1440,4096,8192):
        for k in (-0.03125,0.0001,-1e-99,0.125,1e90):
            for e in ('3','3.0'):
                s=f'sum((i*({k!r}))^{e} for i in 1..={n})'
                tests[s]=math.fsum(((i*k)*(i*k))*(i*k) for i in range(1,n+1))
    a=run(old,tests)
    b=run(exe,tests)
    records=[]
    for (s,ref),x,y in zip(tests.items(),a,b,strict=True):
        assert math.isfinite(y) and math.isclose(y,ref,rel_tol=2e-15,abs_tol=0), (s,y,ref)
        assert math.isclose(x,y,rel_tol=2e-15,abs_tol=0)
        records.append(dict(source=s,prior=x,candidate=y,expected=ref))
    print('PASS',len(records),'ranges. Rounded differently:',sum(x!=y for x,y in zip(a,b)))
    Path('cubes.json').write_text(json.dumps(records,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    compare()

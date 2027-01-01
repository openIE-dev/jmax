"""Audit literal powers against direct multiplication and independently summed products."""
import hashlib, json, math, struct, subprocess as sp, sys
from fractions import Fraction
from pathlib import Path

if not __debug__: raise RuntimeError('Enable assertions')
old,new=map(Path,sys.argv[1:])
cases=[]
want=[]
for n in (1,31,32,33,127,128,129,159,160,161,4096,16384):
    for x in (0.0,-1.0,0.001,1.137,8.423,0.9999999999999999):
        scale=repr(x)
        shift=repr(x*(n+1)/2)
        term=f'(k*{scale}-({shift}))'
        ref=[]
        for k in range(1,n+1):
            delta=k*x-float(shift)
            ref.append(delta*delta)
        # Check correctly rounded products against exact rational squares.
        for k in (1,(n+1)//2,n):
            delta=k*x-float(shift)
            assert float(Fraction.from_float(delta)**2)==ref[k-1]
        want.append(math.fsum(ref))
        for body in (term+'^2',term+'^2.0',term+'*'+term):
            cases.append(dict(op='replace',source=f'sum({body} for k in 1..={n})'))
payload=b''.join(json.dumps(x).encode()+b'\n' for x in cases)
def run(binary,args):
    p=sp.run([binary.resolve(),*args,'session','--json'],input=payload,capture_output=True,timeout=90,check=True)
    answers=list(map(json.loads,p.stdout.splitlines()))
    assert len(answers)==len(cases) and all(v['ok'] and not v['result']['truncated'] for v in answers),next((r for r in answers if not r['ok']),None)
    return [v['result']['numeric'] for v in answers]
prior=run(old,[])
now=run(new,[])
for flags in (['--isolate','--'],['--isolate','--stream','--']):
    assert run(new,flags)==now
def units(a,b):
    assert min(a,b)>=0 and math.isfinite(a) and math.isfinite(b)
    return abs(int.from_bytes(struct.pack('>d',a),'big')-int.from_bytes(struct.pack('>d',b),'big'))
rows=[]
for i,v in enumerate(want):
    group=now[3*i:3*i+3]
    assert group[0]==group[1]==group[2],(i,group)
    assert units(group[0],v)<=1,(i,group,v)
    rows.append(dict(source=cases[i*3]['source'],previous=prior[3*i],square=group[0],reference=v))
out=dict(groups=len(rows),paths=3,replies_per_path=len(cases),changed=sum(r['previous']!=r['square'] for r in rows),
         max_ulp=max(units(r['square'],r['reference']) for r in rows),rows=rows)
print(json.dumps(out,indent=2,allow_nan=False))

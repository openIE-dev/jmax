"""Preserve result bits and charge thresholds across the native batching boundary."""
import hashlib, json, math, os, struct, subprocess, sys
from pathlib import Path

old, new = map(lambda x: Path(x).resolve(), sys.argv[1:3])
def run(exe, *args, body=b'', limit=64000000000):
    return subprocess.run([exe,*args],input=body,capture_output=True,timeout=45,
                          env=dict(PATH='',RAYON_NUM_THREADS='1',JMAX_WORK_LIMIT=str(limit)))

if not __debug__:
    raise RuntimeError('Enable assertions')
for exe,version in [(old,'16'), (new,'17')]:
    assert run(exe,'--version').stdout.strip()==('jmax 0.1.34-rc.'+version).encode()
expressions = []
for count in [1,15,16,17,31,32,33,127,128,129,143,144,145,159,160,161,257,8192]:
    for expression in ['k*0.25', '1.0-(k*0.0000831)^3', 'sin(k*0.005)*cos(k*0.009)',
                       'sqrt(k*1.0)', 'exp(-0.0001*k)', 'abs(100.0-k*1.0)',
                       '1.0/(k*1.0)', '(k*0.001-1.5)^2']:
        expressions.append(f'sum({expression} for k in 1..={count})')
frames = b''.join(json.dumps(dict(op='replace',source=text)).encode()+b'\n' for text in expressions)
def collect(exe, flags):
    p=run(exe,*flags,'session','--json',body=frames)
    assert not p.returncode,(p.returncode,p.stderr[:80])
    rows=list(map(json.loads,p.stdout.splitlines()))
    assert len(rows)==len(expressions)
    values=[]
    for expr,row in zip(expressions,rows):
        assert row['ok'] and not row['result']['truncated'],(expr,row.get('error'))
        n = row['result']['numeric']
        assert math.isfinite(n)
        values.append(struct.pack('>d',n))
    return b''.join(values)
expected = collect(old,[])
for mode in [[],['--isolate','--'],['--isolate','--stream','--']]:
    assert collect(new,mode)==expected
def minimum(exe,expr):
    low, high = 0, 1000000
    while high-low>1:
        mid = (low+high)//2
        p=run(exe,'eval',expr,limit=mid)
        if not p.returncode: high=mid
        else:
            assert p.returncode==78 and b'work budget' in p.stderr
            low=mid
    assert run(exe,'eval',expr,limit=high).returncode==0
    return high
limits={}
for n in (127,128,129,8192):
    expr=f'sum(1.0-(k*0.0000831)^3 for k in 1..={n})'
    threshold=minimum(old,expr)
    assert minimum(new,expr)==threshold
    for delta in (-1,0):
        p=run(new,'--isolate','--work',str(threshold+delta),'--','eval',expr)
        assert (p.returncode==0)==(delta==0)
        if delta: assert not p.stdout and b'work budget' in p.stderr
    limits[n]=threshold
print(json.dumps(dict(cases=len(expressions),modes=3,sha256=hashlib.sha256(expected).hexdigest(),
                      work=limits,engines=[hashlib.sha256(p.read_bytes()).hexdigest() for p in (old,new)])))

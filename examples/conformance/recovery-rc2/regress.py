"""Check the five historical correctness incidents in the JMax blueprint."""
import hashlib, json, math, os, platform, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
def cases():
    checks = []
    for name, expected in [('ratio',None),('valid',4),('function',9),('counted-fn',4),
                           ('iterator-fn',6),('range-fn',10),('selection-fn',[3,4,5,6])]:
        checks.append((name,(HERE/(name+'.jm')).read_text(),expected))
    checks.append(('clamp','clamp(8,1,4)',4))
    for scale in [1.0, 1e-100]:
        a = [[scale*i*j for j in (1,2,3)] for i in (1,2)]
        for fn, result in [('rank',1),('svd',[math.sqrt(70)*scale,0]),
                           ('pinv',[[j*i/(70*scale) for i in (1,2)] for j in (1,2,3)])]:
            checks.append((fn+str(scale),fn+'('+json.dumps(a)+')',result))
    return checks

def require(ok,why):
    if not ok:
        raise ValueError(why)

def equal(x,y):
    if isinstance(y,list):
        return type(x)==list and len(x)==len(y) and all(equal(a,b) for a,b in zip(x,y))
    return type(x) in (float,int) and math.isclose(x,y,rel_tol=1e-12,abs_tol=0)

def validate(records):
    require(set(records)=={key for key,_,_ in cases()},'Case inventory changed')
    for key,_,expected in cases():
        if expected is None:
            require("Assertion failed in ratio" in records[key] and "positive" in records[key],key)
        else:
            require(equal(records[key],expected),(key,records[key],expected))

def native(exe):
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        active = path/'jmax'
        shutil.copy2(exe,active)
        records = {}
        def invoke(*args):
            return subprocess.run([active,*args],cwd=temp,env=dict(HOME=temp,LANG="C",PATH="/usr/bin:/bin"),
                                  text=True,capture_output=True,timeout=15)
        for key,source,expected in cases():
            book=path/'case.jmnb'
            book.write_text(json.dumps(dict(schema='jmax.notebook.v1',cells=[dict(type='code',source=source)])))
            r=invoke('notebook',book,'--fresh','--json')
            row=json.loads(r.stdout)
            require(row['ok']==(expected is not None) and r.returncode==int(expected is None),key)
            records[key]=row['result']['numeric'] if row['ok'] else row['error']
            if (HERE/(key+'.jm')).exists():
                raw=invoke('run',HERE/(key+'.jm'))
                if expected is None:
                    require(raw.returncode==1 and "Assertion failed" in raw.stderr and not raw.stdout.strip(),raw)
                else:
                    require(raw.returncode==0 and equal(json.loads(raw.stdout),expected),raw)
        validate(records)
        return dict(platform=platform.machine(),version=invoke('--version').stdout.strip(),
                    executable=hashlib.sha256(active.read_bytes()).hexdigest(),results=records)

if __name__=="__main__":
    if sys.argv[1]=='--inputs':
        print(json.dumps({key:source for key,source,_ in cases()}))
    elif sys.argv[1]=='--browser':
        validate(json.loads(Path(sys.argv[2]).read_bytes())["results"])
        print('14 regression checks passed')
    else:
        print(json.dumps(native(Path(sys.argv[1])),indent=2,allow_nan=False))

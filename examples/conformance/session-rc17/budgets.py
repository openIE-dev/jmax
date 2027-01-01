"""Replay each fixed notebook at five simultaneous limits and individual deficits."""
from concurrent.futures import ThreadPoolExecutor
import hashlib,json,subprocess,sys,tempfile
from pathlib import Path

exe=Path('jmax').resolve()
if not __debug__ or hashlib.sha256(exe.read_bytes()).hexdigest()!='385863f740a82f393c4a1b972efee81eff5f115c1fbb408d8f2638af9b611ec5':
    raise ValueError('Use verified rc.17 with assertions')
def load(file): return json.loads(Path(file).read_text())
cases=load('controls.json')|load('cases.json')
bounds=load('bounds.json')
assert len(cases)==124 and set(cases)==set(bounds)

def run(name):
    case=cases[name]
    limits=bounds[name]
    with tempfile.TemporaryDirectory() as folder:
        src=json.dumps(dict(schema='jmax.notebook.v1',cells=[dict(type='code',source=case['input'])])).encode()
        path=Path(folder)/'work.jmnb'
        path.write_bytes(src)
        def check(settings,reason):
            args=[arg for k,v in settings.items() for arg in ('--'+k,str(v))]
            p=subprocess.run([exe,'--isolate',*args,'--input',path.name,'--','notebook',path.name,'--fresh','--json'],
                    env={'PATH':'','LANG':'C','HOME':folder},capture_output=True,cwd=folder,timeout=30)
            if p.returncode==0:
                assert not p.stderr and hashlib.sha256(p.stdout).hexdigest()==limits['reply'],name
                return True
            assert p.returncode==2 and not p.stdout and reason and reason in p.stderr,(name,settings,p.returncode,p.stderr[:120])
            return False
        exact={'input-bytes':limits['input_bytes'],'output-bytes':limits['output_bytes']}
        reasons={'work':b'work budget','depth':b'depth budget','heap-bytes':b'heap budget'}
        for key,start in [('work',4096),('depth',256),('heap-bytes',1048576)]:
            lo,hi=0,start
            while not check({key:hi},reasons[key]):
                lo,hi=hi,hi*2
            while lo+1<hi:
                mid=(lo+hi)//2
                if check({key:mid},reasons[key]):hi=mid
                else:lo=mid
            assert lo>=1
            exact[key]=hi
        for _ in range(2):
            assert check(exact,None)
            for key,reason in reasons.items():
                assert not check(exact|{key:exact[key]-1},reason),(name,key)
            assert check(exact,None) and src==path.read_bytes()
        return name,exact

with ThreadPoolExecutor(3) as pool:
    results={}
    for name,limits in pool.map(run,cases):
        results[name]=limits
        if len(results)%20==1:print(len(results),name,limits,flush=True)
Path('resources.json').write_text(json.dumps(results,sort_keys=True,indent=2)+'\n')
print('PASS',len(results),'combined five-limit replays and repeated individual refusals')

"""Find exact native JSON budgets, then exercise all five together on both transports."""
import concurrent.futures, hashlib, json, os, subprocess, tempfile
from pathlib import Path

def load(name):
    return json.loads(Path(name+'.json').read_text())

exe=Path('jmax').resolve()
if not __debug__ or hashlib.sha256(exe.read_bytes()).hexdigest()!='1cf3b9bedf5dc80d83857a050609bf6d4283eb18fe0b71298928672e607ef318':
    raise ValueError('Use the Linux rc.23 preview with assertions enabled.')
cases=load('controls') | load('cases')
native=load('native')
assert len(native)==124 and cases.keys()==native.keys()

def study(key):
    frame=(json.dumps(dict(op='replace',source=cases[key]['input']),separators=(',',':'))+'\n').encode()
    with tempfile.TemporaryDirectory() as d:
        def run(limits,live=False):
            flags=[s for name,n in limits.items() for s in ('--'+name,str(n))]
            if live:flags.append('--stream')
            return subprocess.run([exe,'--isolate','--address-bytes','67108864',*flags,'--','session','--json'],
                cwd=d,env=dict(PATH='',HOME=d,LANG='C'),input=frame,capture_output=True,timeout=30)
        first=run({})
        assert not first.returncode and not first.stderr,(key,first.stderr[:80])
        answer=json.loads(first.stdout)
        assert answer['ok'] and not answer['result']['truncated'] and answer['result']['numeric']==native[key],key

        def check(flags,live=False,deficit=''):
            p=run(flags,live)
            if p.returncode==0:
                assert not p.stderr and p.stdout==first.stdout,(key,flags)
                return True
            category=deficit.split('-')[0].encode()+b' budget'
            assert deficit and p.returncode==2 and not p.stdout and (category in p.stderr or
                (deficit=='input-bytes' and b'stdin budget' in p.stderr)),(key,flags,live,p.returncode,p.stderr[:110])
            return False

        limits={'input-bytes':len(frame),'output-bytes':len(first.stdout)}
        for name,high in [('work',4096),('depth',32),('heap-bytes',65536)]:
            low=0
            while not check({name:high},False,name):
                low,high=high,2*high
                assert high<=67108864,key
            while low+1<high:
                mid=(low+high)//2
                if check({name:mid},False,name):high=mid
                else:low=mid
            limits[name]=high
        results={}
        for live in (False,True):
            assert check(limits,live)
            errors=[]
            for name,n in limits.items():
                assert n>1,(key,name,n)
                assert not check(limits|{name:n-1},live,name),(key,live,name,n)
                assert check(limits,live)
                errors.append(name)
            results['stream' if live else 'batch']=errors
        return key,dict(limits=limits,refusals=results,reply=hashlib.sha256(first.stdout).hexdigest())

if __name__=='__main__':
    checks={}
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        for k,report in pool.map(study,sorted(cases)):
            checks[k]=report
            if len(checks)%10==0:print(len(checks),flush=True)
    Path('json-limits.json').write_text(json.dumps(checks,indent=2)+'\n')
    print('PASS 124 isolated JSON cases and 1240 deficits with fresh-process recovery')

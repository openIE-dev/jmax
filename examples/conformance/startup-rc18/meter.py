"""Each assistant project must have a file grant and explicit notebook access."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib,json,subprocess,tempfile
exe=Path('jmax').resolve()
assert __debug__ and hashlib.sha256(exe.read_bytes()).hexdigest()=='ce1285bad7e8ee89f3a6b24e6a1c52c3b0b4c1465b5b1348d8b9e42b6669cb65'
cases=json.loads(Path('controls.json').read_text())|json.loads(Path('cases.json').read_text())
bounds=json.loads(Path('bounds.json').read_text())
assert len(cases)==len(bounds)==124
file='work.jmnb'
body=(json.dumps(dict(id=1,method='tools/call',params=dict(name='notebook',
       arguments=dict(file=file,fresh=True,json=True))))+'\n{"id":2,"method":"ping"}\n').encode()
def test(key):
    with tempfile.TemporaryDirectory() as home:
        path=Path(home)/file
        source=json.dumps(dict(schema='jmax.notebook.v1',cells=[dict(type='code',source=cases[key]['input'])])).encode()
        path.write_bytes(source)
        def invoke(flags):
            opts=[arg for k,v in flags.items() for arg in ('--'+k,str(v))]
            p=subprocess.run([exe,'--isolate',*opts,'--input',file,'--',
                'mcp','--allow-tool','notebook','--read',file],cwd=home,input=body,
                capture_output=True,timeout=40,env=dict(PATH='',LANG='C',HOME=home))
            if p.returncode:
                assert p.returncode==2 and not p.stdout,(key,flags,p.returncode,p.stderr[:120])
                return False,p.stderr
            a,b=map(json.loads,p.stdout.splitlines())
            assert b['result']=={} and a['id']==1 and not p.stderr
            result=a['result']
            text=result['content'][0]['text'].encode()
            if result['isError']:
                return False,text
            assert hashlib.sha256(text).hexdigest()==bounds[key]['reply']
            return True,p.stdout
        ok,reference=invoke({})
        assert ok
        exact={}
        for name,hi in [('work',1000000),('depth',256),('heap-bytes',8388608)]:
            lo=0
            def check(n):
                success,data=invoke({name:n})
                if success:
                    assert data==reference
                else:
                    assert name.split('-')[0].encode()+b' budget' in data,(key,name,n,data[:140])
                return success
            while not check(hi):
                lo,hi=hi,hi*2
                assert hi<=268435456
            while lo+1<hi:
                mid=(lo+hi)//2
                if check(mid):hi=mid
                else:lo=mid
            assert lo>0
            exact[name]=hi
        assert invoke(exact)==(True,reference),(key,exact)
        failures={}
        for name in exact:
            lowered=exact|{name:exact[name]-1}
            ok,err=invoke(lowered)
            assert not ok and name.split('-')[0].encode()+b' budget' in err,(key,name,err[:120])
            assert invoke(lowered)==(False,err)
            failures[name]=hashlib.sha256(err).hexdigest()
        assert invoke(exact)==(True,reference) and path.read_bytes()==source
        return key,dict(limits=exact,errors=failures,reply=bounds[key]['reply'])

with ThreadPoolExecutor(3) as pool:
    results={}
    for name,result in pool.map(test,cases):
        results[name]=result
        if len(results)%15==1:print(len(results),name,result['limits'],flush=True)
Path('assistant-budgets.json').write_text(json.dumps(results,indent=2,sort_keys=True)+'\n')
print('PASS',len(results),'assistant notebook work, depth and heap thresholds with repeated deficits')

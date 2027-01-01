"""Check synthetic calculator requests and post-refusal recovery over the MCP protocol."""
import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
exe=Path('jmax').resolve()
if not __debug__ or hashlib.sha256(exe.read_bytes()).hexdigest()!='ce1285bad7e8ee89f3a6b24e6a1c52c3b0b4c1465b5b1348d8b9e42b6669cb65':
    raise ValueError('Expected verified rc.18')
cases=json.loads(Path('controls.json').read_text())|json.loads(Path('cases.json').read_text())
assert len(cases)==124
def request(expr):
    msg=dict(id=1,method='tools/call',params=dict(name='eval',arguments=dict(expr=expr)))
    return (json.dumps(msg)+'\n{"id":2,"method":"ping"}\n').encode()

def run(msg,flags=(),grant=True):
    p=subprocess.run([exe,'--isolate',*flags,'--','mcp','--allow-tool','eval' if grant else 'stats'],
                     input=msg,capture_output=True,timeout=30,cwd=home,env=dict(HOME=home,LANG='C',PATH=''))
    if p.returncode:
        assert p.returncode==2 and not p.stdout and b'budget' in p.stderr,(flags,p.returncode,p.stderr[:110])
        return False,p.stderr.decode()
    a,b=map(json.loads,p.stdout.splitlines())
    assert b['id']==2 and b['result']=={} and a['id']==1
    result=a['result']
    return not result['isError'],result['content'][0]['text']

def sweep(msg):
    ok,value=run(msg)
    assert ok,value
    exact={}
    for flag,hi,reason in [('--work',1000000,'work budget'),('--depth',256,'depth budget'),('--heap-bytes',8388608,'heap budget')]:
        def check(n):
            ok,text=run(msg,[flag,str(n)])
            if ok: assert text==value
            else: assert reason in text,(flag,n,text[:120])
            return ok
        lo=0
        assert check(hi)
        while hi>lo+1:
            mid=(hi+lo)//2
            if check(mid):hi=mid
            else:lo=mid
        assert lo and all(not check(lo) and check(hi) for _ in range(2))
        exact[flag]=hi
    return exact

with tempfile.TemporaryDirectory() as home:
    all_results={}
    for name,data in cases.items():
        msg=request(data['input'])
        assert run(msg,grant=False)==(False,'tool not available')
        result=run(msg)
        assert run(msg,['--stream'])==result,name
        ok,text=result
        all_results[name]=dict(ok=ok,sha256=hashlib.sha256(text.encode()).hexdigest())
    print('Calculator accepted',sum(r['ok'] for r in all_results.values()),'of',len(cases),flush=True)
    costs={}
    for n in (127,128,129,2048,16384):
        msg=request(f'sum((k*1.25-640.625)^2 for k in 1..={n})')
        costs[n]=sweep(msg)
        print(n,costs[n],flush=True)
    Path('assistant.json').write_text(json.dumps(dict(cases=all_results,limits=costs),indent=2,sort_keys=True)+'\n')

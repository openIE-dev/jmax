"""Test all five assistant budgets together for one complete frame in both transport modes."""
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
        frame = body.splitlines(keepends=True)[0]
        def run(flags, stream):
            opts = [arg for k,v in flags.items() for arg in ('--'+k,str(v))]
            return subprocess.run([exe,'--isolate',*(['--stream'] if stream else []),*opts,
                '--input',file,'--','mcp','--allow-tool','notebook','--read',file],
                cwd=home,input=frame,capture_output=True,timeout=40,
                env=dict(PATH='',LANG='C',HOME=home))
        initial = run({}, False)
        assert initial.returncode==0 and not initial.stderr and len(initial.stdout.splitlines())==1
        answer = json.loads(initial.stdout)['result']
        assert not answer['isError'] and hashlib.sha256(answer['content'][0]['text'].encode()).hexdigest()==bounds[key]['reply']
        exact = meters[key]['limits']|{'input-bytes':len(source)+len(frame),'output-bytes':len(initial.stdout)}
        refused = {}
        for stream in (False,True):
            def recover():
                p=run(exact,stream)
                assert p.returncode==0 and not p.stderr and p.stdout==initial.stdout,(key,stream,p.stderr[:90])
            recover()
            for name in exact:
                flag=name.split('-')[0]
                p=run(exact|{name:exact[name]-1},stream)
                if name in ('work','depth','heap-bytes') and p.returncode==0:
                    assert p.returncode==0 and not p.stderr,(key,name,stream,p.stderr[:90])
                    refusal=json.loads(p.stdout)['result']
                    assert refusal['isError'] and flag+' budget' in refusal['content'][0]['text'],(key,name,stream)
                else:
                    assert p.returncode==2 and not p.stdout and (flag.encode()+b' budget' in p.stderr or (flag=='input' and b'stdin budget' in p.stderr)),(key,name,stream,p.stderr[:90])
                refused[('stream/' if stream else 'batch/')+name]=True
                recover()
        assert path.read_bytes()==source
        return key,dict(exact=exact,refused=sorted(refused),reply=bounds[key]['reply'])

meters=json.loads(Path('assistant-budgets.json').read_text())
assert set(meters)==set(cases)==set(bounds) and len(meters)==124
with ThreadPoolExecutor(3) as pool:
    results=dict(pool.map(test,cases))
Path('frames.json').write_text(json.dumps(results,indent=2,sort_keys=True)+'\n')
print('PASS 124 assistant projects on both transports at all five limits, 1240 refusals and recoveries')

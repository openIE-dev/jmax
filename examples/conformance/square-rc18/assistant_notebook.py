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
        def call(tool=True,grant=True,stream=False):
            p=subprocess.run([exe,'--isolate',*(['--stream'] if stream else []),'--input',file,'--',
                'mcp','--allow-tool','notebook' if tool else 'eval',*(['--read',file] if grant else [])],
                cwd=home,input=body,capture_output=True,timeout=40,env=dict(PATH='',LANG='C',HOME=home))
            assert p.returncode==0,(key,p.stderr[:120])
            a,b=map(json.loads,p.stdout.splitlines())
            assert b['result']=={} and a['id']==1
            result=a['result']
            text=result['content'][0]['text']
            assert result['isError']!=bool(tool and grant),(key,tool,grant,text[:140])
            if tool and grant:
                assert hashlib.sha256(text.encode()).hexdigest()==bounds[key]['reply'],(key,text[:165])
            return text
        first=call()
        denied=call(tool=False)
        withheld=call(grant=False)
        assert call(stream=True)==first and path.read_bytes()==source
        return key,dict(reply=bounds[key]['reply'],denied=denied,withheld=withheld)
with ThreadPoolExecutor(2) as pool:
    results=dict(pool.map(test,cases))
Path('assistant-notebooks.json').write_text(json.dumps(results,indent=2,sort_keys=True)+'\n')
print('PASS',len(results),'assistant notebooks with grant checks and streaming recovery')

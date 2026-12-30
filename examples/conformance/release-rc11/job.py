"""Native job accounting and direct private-input recovery using synthetic records only."""
from pathlib import Path
import os,sys,hashlib,json,subprocess,tempfile
if not __debug__: raise ValueError("assertions required")
exe=Path(sys.argv[1]).resolve()
names=json.loads(Path(sys.argv[2]).read_text())['help']
assert len(names)==99
def run(*args,data=b'',work=64000000000):
    p=subprocess.run([exe,*args],input=data,capture_output=True,timeout=35,
          env=dict(PATH="",HOME=str(Path.cwd()),TMPDIR=str(Path.cwd()),JMAX_WORK_LIMIT=str(work)))
    assert b'PRIVATE_SAMPLE' not in p.stdout+p.stderr
    return p
def call(n,work,mode):
    messages=[dict(id=i,method='tools/call',params=dict(name='eval',arguments=dict(expr='6*7'))) for i in range(n)]
    messages.append(dict(id=n,method='ping'))
    data=b''.join(json.dumps(obj).encode()+b'\n' for obj in messages)
    flags=[] if mode=='direct' else ['--isolate','--work',str(work)]+(['--stream'] if mode=='stream' else [])+['--']
    p=run(*flags,'mcp','--allow-tool','eval',data=data,work=work)
    assert p.returncode==0,(p.returncode,p.stderr[:120])
    results=[json.loads(x)['result'] for x in p.stdout.splitlines()]
    assert len(results)==n+1 and results[-1]=={}
    for obj in results[:-1]:
        msg=obj['content'][0]['text']
        assert ('execution work budget exceeded' in msg if obj['isError'] else 'I64(42)' in msg),msg[:80]
    return [not obj['isError'] for obj in results[:-1]]
with tempfile.TemporaryDirectory() as d:
    os.chdir(d)
    for name in names:
        p=run(*name.split(),'clientSecret=PRIVATE_SAMPLE')
        assert p.returncode==2 and not p.stdout and b'sensitive content withheld' in p.stderr,name
    for name,cmd,body in [('sample.jm','run','sessionId=PRIVATE_SAMPLE'),
        ('sample.jmnb','notebook',r'{"session\u0049d":"PRIVATE_SAMPLE","sessionId":"ok"}')]:
        Path(name).write_text(body)
        p=run(cmd,name)
        assert p.returncode and b'sensitive content withheld' in p.stderr
    p=run(data=b'sessionId=PRIVATE_SAMPLE\n6*7\nexit\n')
    assert b'42' in p.stdout and b'sensitive content withheld' in p.stderr
    p=run('session','--json',data=b'{"source":"sessionId\\u003dPRIVATE_SAMPLE","op":"append"}\n{"source":"6*7","op":"append"}\n')
    a,b=map(json.loads,p.stdout.splitlines())
    assert not a['ok'] and b['result']['numeric']==42
    p=run('mcp','--allow-tool','eval',data=b'{"id":1,"method":"tools/call","params":{"name":"eval","arguments":{"expr":"sessionId\\u003dPRIVATE_SAMPLE","expr":"6*7"}}}\n{"id":2,"method":"ping"}\n')
    a,b=map(json.loads,p.stdout.splitlines())
    assert a['result']['isError'] and 'sensitive' in a['result']['content'][0]['text'] and b['result']=={}
    modes={}
    for mode in ('direct','batch','stream'):
        # A child must have enough to solve the first expression. A reset per
        # request would allow all three. Repeating a new job must restore it.
        good=call(12,100000,mode)
        assert all(good)
        limited=call(3,4100,mode)
        assert limited[0] and not limited[-1] and call(3,4100,mode)==limited,(mode,limited)
        assert call(1,4100,mode)==[True]
        modes[mode]=limited
    print(json.dumps(dict(binary=hashlib.sha256(exe.read_bytes()).hexdigest(),direct=len(names),
        files=2,recovered=3,successful_calls=12,limited=modes),indent=2))

"""Run synthetic inputs only. Ensure denied jobs cannot contaminate subsequent requests."""
import hashlib, json, os, subprocess, sys, tempfile
from pathlib import Path
exe=Path(sys.argv[1]).resolve()
if not __debug__:raise ValueError('enable assertions')
names=list(json.loads(Path(sys.argv[2]).read_text())['help'])
assert len(names)==99
def run(argv,**kw):
    p=subprocess.run([exe,*argv],capture_output=True,timeout=25,**kw)
    assert b'JMAX_PRIVATE' not in p.stdout+p.stderr
    return p
with tempfile.TemporaryDirectory() as d:
    os.chdir(d)
    tests=0
    for name in names:
        for argv in ([name,'sessionId','=','JMAX_PRIVATE'],[name,'gho_JMAX_PRIVATE'],[name,'Bearer','JMAX_PRIVATE']):
            p=run(argv)
            assert p.returncode==2 and b'sensitive content withheld' in p.stderr and not p.stdout
            tests+=1
    for value in ['0','x','-1','1073741825']:
        p=run(['--isolate','--heap-bytes',value,'--','eval','6*7'])
        assert p.returncode==2 and b'invalid execution limit' in p.stderr
        p=run(['eval','6*7'],env=dict(os.environ,JMAX_HEAP_BYTES=value))
        assert p.returncode==2 and b'invalid heap limit' in p.stderr
    for args,data in [([],b'42\nexit\n'),(['session','--json'],b'{"op":"append","source":"42"}\n'),(['mcp'],b'{"id":1,"method":"ping"}\n')]:
        p=run(['--isolate','--heap-bytes','1','--stream','--',*args],input=b'')
        assert p.returncode==2 and b'heap budget' in p.stderr,(args,p.stderr)
        p=run(['--isolate','--heap-bytes','16777216','--stream','--',*args],input=data)
        assert p.returncode==0 and p.stdout
    p=run(['--isolate','--heap-bytes','1','--heap-bytes','2','--','eval','6*7'])
    assert p.returncode==2 and b'duplicate' in p.stderr
    p=run(['--isolate','--heap-bytes','16777216','--','eval','6*7'])
    assert p.returncode==0 and p.stdout.strip()==b'I64(42)'
print(json.dumps(dict(binary=hashlib.sha256(exe.read_bytes()).hexdigest(),private=tests,invalid=9,streams=3,recovery=42),indent=2))

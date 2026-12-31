"""Local synthetic policy regression. Check structured keys and preserve calculations."""
from pathlib import Path
import hashlib,json,sys,tempfile,subprocess
if not __debug__:raise ValueError("enable assertions")
exe=Path(sys.argv[1]).resolve()
keys="database-url databaseurl signing-key session-id session_token sessiontoken session-token webhook_secret security_token securitytoken security-token connection-string auth_token authtoken auth-token".split()
names=[*json.loads(Path(sys.argv[2]).read_text())['help'],'']
assert len(names)==100
def check(args,data=b''):
    p=subprocess.run([exe,*args],input=data,capture_output=True,timeout=10)
    assert p.returncode==2 and not p.stdout and b'SAMPLE_ONLY' not in p.stderr and b'sensitive content withheld' in p.stderr,(args,p.returncode,p.stderr[:140])
with tempfile.TemporaryDirectory() as tmp:
    import os
    os.chdir(tmp)
    for name in names:
        for key in keys:check([*name.split(),key+'=SAMPLE_ONLY'])
    for cmd in [[],['session','--json'],['mcp']]:
        for key in keys:
            line=json.dumps(key).replace('-','\\u002d').replace('_','\\u005f')
            check(['--isolate','--stream','--',*cmd],(line+'\n: "SAMPLE_ONLY"\n').encode())
    assert subprocess.check_output([exe,'--isolate','--','eval','6*7']).strip()==b'I64(42)'
print(json.dumps(dict(binary=hashlib.sha256(exe.read_bytes()).hexdigest(),fields=keys,argv=len(names)*len(keys),stream=3*len(keys),recovery=42)))

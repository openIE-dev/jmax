"""Run the same 124 public numerical expressions on a pinned native binary."""
from pathlib import Path
import hashlib, json, math, os, platform, subprocess, sys, tempfile

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    exe=Path(sys.argv[1]).resolve()
    digest=sha(exe)
    system=platform.system()
    machine=platform.machine().lower()
    expected={
        ('Linux','aarch64'):('bf69a30369b0a3e48941a75b6e12f4fe9d526c1b5bc34ce6b1c3f3b8580be534','0.1.34-rc.24'),
        ('Linux','x86_64'):('b619d411b2e327363b935af25c8e1bb3feb81766519d52f3b5e7d9bf0a0aba17','0.1.34-rc.24'),
    }
    binary,version=expected[system,machine]
    if digest!=binary:
        raise ValueError('Wrong native build')
    cases=json.loads(Path('cases.json').read_bytes()) | json.loads(Path('controls.json').read_bytes())
    if len(cases)!=124 or not __debug__:
        raise ValueError('Check fixture count and enable validation')
    rows={}
    with tempfile.TemporaryDirectory() as home:
        env={k:v for k,v in os.environ.items() if k.upper() in ('SYSTEMROOT','WINDIR')}
        env.update(HOME=home,USERPROFILE=home,PATH='',TEMP=home,TMP=home,LANG='C')
        def run(args,data=b''):
            p=subprocess.run([exe,*args],cwd=home,env=env,capture_output=True,input=data,timeout=60)
            if p.returncode or p.stderr:
                raise RuntimeError(args,p.returncode,p.stderr[:120])
            return p.stdout
        assert run(['--version']).decode().strip()=='jmax '+version
        for key,c in sorted(cases.items()):
            frame=(json.dumps(dict(op='replace',source=c['input']),separators=(',',':'))+'\n').encode()
            raw=run(['session','--json'],frame)
            reply=json.loads(raw)
            value=reply.get('result',{}).get('numeric') if reply.get('ok') else None
            if reply.get('ok') and reply['result'].get('truncated'):
                raise ValueError(key)
            rows[key]=dict(input=hashlib.sha256(frame).hexdigest(),ok=reply.get('ok'),value=value)
        assert sha(exe)==digest
    data=dict(system=system,machine=machine,version=version,binary=binary,answers=rows)
    Path('native-report.json').write_bytes((json.dumps(data,indent=2,allow_nan=False)+'\n').encode())
    print(system,version,len(rows),'replies',sum(x['value'] is not None for x in rows.values()),'numeric')


if __name__=='__main__':
    main()

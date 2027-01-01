"""One- and two-frame line boundaries, with no output from a rejected frame."""
import json, subprocess, tempfile
from json_limits import exe

frame=b'{"op":"replace","source":"abs(0.4)"}'
with tempfile.TemporaryDirectory() as home:
    def run(data,n,live):
        return subprocess.run([exe,'--isolate','--work',str(n),*(['--stream'] if live else []),'--','session','--json'],
            input=data,capture_output=True,timeout=30,cwd=home,env={'PATH':'','HOME':home,'LANG':'C'})
    checks=0
    for ending in [b'',b'\n',b'\r\n']:
        for count in [1,2]:
            data=(frame+b'\n')*(count-1)+frame+ending
            a,b=0,2048
            while b-a>1:
                mid=(a+b)//2
                if run(data,mid,False).returncode==0:b=mid
                else:a=mid
            reference=run(data,b,False)
            assert reference.returncode==0 and not reference.stderr
            lines=reference.stdout.splitlines(keepends=True)
            assert len(lines)==count and all(json.loads(x)['result']['numeric']==0.4 for x in lines)
            for live in (False,True):
                p=run(data,b,live)
                assert p.returncode==0 and not p.stderr and p.stdout==reference.stdout
                for n in [b-1,b-2]:
                    p=run(data,n,live)
                    assert p.returncode==2 and b'work budget exceeded' in p.stderr,(count,n,p.stderr)
                    assert p.stdout==(b''.join(lines[:-1]) if live else b''),(count,n,live,p.stdout)
                    checks+=1
            print(ending,count,b)
    print('PASS',checks,'tight work limits across batch and stream')

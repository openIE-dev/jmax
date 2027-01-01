"""Run the optional client with a temporary home and both verified installer assets."""
import json,os,subprocess,sys,tempfile
from pathlib import Path

base=Path.cwd()
with tempfile.TemporaryDirectory() as folder:
    home=Path(folder)
    env={'LANG':'C','PATH':'/usr/bin','HOME':str(home)}
    client=home/'client20.py'
    client.write_bytes((base/'client20.py').read_bytes())
    installer=home/'install.py'
    def run(*args,data=b'6*7\n'):
        return subprocess.run([sys.executable,'-I',client,*args],cwd=home,env=env,
                              input=data,capture_output=True,timeout=20)
    def refused(*args,data=b'6*7\n'):
        p=run(*args,data=data)
        assert p.returncode!=0 and not p.stdout,(p.returncode,p.stdout[:60])
    refused()
    installer.write_bytes((base/'install.py').read_bytes())
    refused()
    subprocess.run([sys.executable,'-I',installer,'install',next(base.glob('jmax-*.tar'))],
                   cwd=home,env=env,check=True)
    p=run(data=b'6*7\n5+7\r\n8*7')
    assert p.returncode==0 and [json.loads(x)['result']['numeric'] for x in p.stdout.splitlines()]==[42,12,56]
    # The isolated runner closes its stream on a withheld diagnostic.
    refused(data=b'1+\n6*7\n')
    recovered=run()
    assert recovered.returncode==0 and json.loads(recovered.stdout)['result']['numeric']==42
    for option in ['--input','--allow-tool','--read']:
        refused(option,'arbitrary')
    for work in (0,362,64000000001):
        refused('--work',str(work),data=b'abs(0.4)\n')
    for frame in (b'\xff',b'a'*1_500_001,b'"'*800_000):
        refused(data=frame)
    p=run('--work','363',data=b'abs(0.4)\n')
    assert p.returncode==0 and json.loads(p.stdout)['result']['numeric']==0.4
    installer.write_text('raise SystemExit(0)')
    refused()
    print('PASS three expressions, denied grants, invalid frames, exact work boundary, recovery and installer pin')

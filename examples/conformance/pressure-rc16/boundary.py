"""Replay every fixed numerical case through the published isolated notebook path."""
from pathlib import Path
import hashlib, json, os, subprocess, sys, tempfile

root=Path.cwd()
if not __debug__: raise RuntimeError("Enable assertions")
launcher=Path(sys.argv[1]).resolve()
inputs=[root/'conformance/evidence/inventory-v1/controls.json',root/'examples/conformance/survival-v1/cases.json']
cases={}
for p in inputs:
    cases.update(json.loads(p.read_text()))
assert len(cases)==124
out=Path('results')
out.mkdir(exist_ok=True)
log={}
results={}
with tempfile.TemporaryDirectory() as temp:
    home=Path(temp)
    env={'HOME':temp,'PATH':'','LANG':'C'}
    subprocess.run([sys.executable,'-I',root/'install.py','install',root/'linux.tar'],
                   env=env,cwd=temp,check=True)
    for i,(name,item) in enumerate(cases.items()):
        project=home/str(i)
        project.mkdir()
        src=json.dumps(dict(schema='jmax.notebook.v1',cells=[dict(type='code',source=item['input'])])).encode()
        (project/'work.jmnb').write_bytes(src)
        command=['notebook','work.jmnb','--fresh','--json']
        def invoke(grant,*opts):
            args=['--input','work.jmnb'] if grant else []
            return subprocess.run([sys.executable,'-I',launcher,*opts,*args,'--',*command],
                   cwd=project,env=env,timeout=45,capture_output=True)
        a=invoke(True)
        assert a.returncode==0 and not a.stderr,(name,a.stderr[:160])
        response=json.loads(a.stdout)
        assert response['ok'] and not response['result']['truncated'],name
        n,m=len(src),len(a.stdout)
        def limits(x,y):return ['--input-bytes',str(x),'--output-bytes',str(y)]
        for reason,job in [('withheld',invoke(False)),('input',invoke(True,*limits(n-1,m))),
                           ('output',invoke(True,*limits(n,m-1)))]:
            assert job.returncode!=0 and not job.stdout and job.stderr,(name,reason,job.returncode,job.stdout[:120])
        replay=invoke(True,*limits(n,m))
        assert replay.returncode==0 and replay.stdout==a.stdout and not replay.stderr,(name,replay.stderr[:120])
        assert list(project.iterdir())==[project/'work.jmnb'] and (project/'work.jmnb').read_bytes()==src
        results[name]=response['result']['numeric']
        log[name]=dict(input_bytes=n,output_bytes=m,reply=hashlib.sha256(a.stdout).hexdigest())
        if i%20==0:print('replayed',i+1,flush=True)
for filename,data in [('native',results),('bounds',log)]:
    (out/(filename+'.json')).write_text(json.dumps(data,sort_keys=True,allow_nan=False,indent=2)+'\n')
print('PASS',len(results),'exact input and output, one less, withheld grant, recovery')

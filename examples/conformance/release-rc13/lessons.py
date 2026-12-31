"""Run the reviewed tutorial programs and reference checks on a clean copy."""
from pathlib import Path
import sys,hashlib,re,json,subprocess,tempfile,os
if not __debug__:raise ValueError('enable assertions')
exe=Path(sys.argv[1]).resolve()
def sha(b):return hashlib.sha256(b).hexdigest()
out=[]
def block(doc,i):
    text=Path(doc).read_text()
    body=list(re.finditer(r"^ {0,3}(`{3,}|~{3,})([^\n]*)\n(.*?)^ {0,3}\1[ \t]*$",text,re.M|re.S))[i-1][3]
    out.append(dict(doc=doc,block=sha(body.encode()),outputs=[]))
    return body
def run(cwd,*cmd):
    p=subprocess.run(cmd,cwd=cwd,capture_output=True,timeout=120)
    if p.returncode:
        print(out[-1]['doc'],p.stderr[-340:],file=sys.stderr)
        out[-1]['error']=p.returncode
    out[-1]['outputs'].append(sha(p.stdout))
    return p.stdout
with tempfile.TemporaryDirectory() as home:
    os.environ['HOME']=os.environ['TMPDIR']=home
    wd=Path(home)
    for doc,i in [('hello',1),('tutorial/index',2),('tutorial/index',5)]:
        (wd/'demo.jm').write_text(block('docs/src/'+doc+'.md',i))
        result=run(wd,exe,'run','demo.jm')
        if i==5:
            assert any(b'<svg' in f.read_bytes() for f in wd.glob('*.svg')),result
        else:assert float(result)==5
    py=sys.executable
    for folder,tests in {
      'common-v1':[['check.py']],
      'science-v1':[['check.py']],
      'rf-window-v1':[['compare.py','--jmax',exe],['-m','unittest','test_compare']],
      'sessions-v1':[['observer/check.py',exe,'observer/control.jmnb'],['../engineer-v1/review.py',exe,'../engineer-v1/reference.jmnb']],
      'development/accelerators':[['check.py',*['../../../../conformance/evidence/accelerators-0.1.0/'+k+'.json' for k in ('cpu','metal','cuda','browser')]]]
    }.items():
        d='examples/conformance/'+folder
        block(d+'/README.md',1)
        for args in tests:run(d,py,'-B',*args)
    block('docs/src/reference/parity.md',10)
    run('examples/conformance',py,'-B','check-boundaries.py',exe)
print(json.dumps(dict(binary=sha(exe.read_bytes()),results=out),indent=2))

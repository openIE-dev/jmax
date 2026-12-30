"""Replay the actual mixed CPU and GPU CLI example with a separate Metal build."""
import json,hashlib,sys,subprocess,re,tempfile,shutil,shlex,os
from pathlib import Path
if not __debug__:raise RuntimeError("enable assertions")
doc=Path('docs/src/reference/cli.md').read_text()
chapter=doc.split('## Neural classification',1)[1]
block=re.search(r'(?ms)^\x60{3}sh\n(.*?)^\x60{3}',chapter)[1]
src=Path('examples/neural_031/input-719.json')
paths=[Path(p).resolve() for p in sys.argv[1:]]
assert len(paths)==2 and len(block.splitlines())==2
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
report=dict(block=hashlib.sha256(block.encode()).hexdigest(),input=sha(src),runs={})
with tempfile.TemporaryDirectory() as folder:
    root=Path(folder)
    shutil.copy(src,root/src.name)
    for name,exe,line in zip(('cpu','gpu'),paths,block.splitlines()):
        args=shlex.split(line)
        dst=root/(name+'.json')
        assert args==['jmax','network',src.name]+(['--backend','gpu'] if name=='gpu' else [])+['--out',dst.name]
        assert subprocess.check_output([exe,'--version']).strip()==b'jmax 0.1.34-rc.11'
        p=subprocess.run([exe,*args[1:]],cwd=root,capture_output=True,timeout=90,check=True)
        data=json.loads(p.stdout)
        assert data==json.loads(dst.read_bytes()) and data['execution']['backend']==name
        if name=='gpu':assert data['execution']['api']=='Metal'
        report['runs'][name]=dict(binary=sha(exe),output=sha(dst),command=line,exit=p.returncode)
    assert sha(src)==sha(root/src.name)
print(json.dumps(report,indent=2))

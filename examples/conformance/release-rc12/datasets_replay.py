"""Reproduce the nine documented cross-reader workflows in clean directories."""
from pathlib import Path
import subprocess,tarfile,tempfile,shutil,re,os,json,hashlib
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if not __debug__:raise ValueError('assertions required')
pins={name:h for h,name in (line.split() for line in Path('archives.sha256').read_text().splitlines())}
receipts=[]
for src in sorted(Path('examples').glob('datasets*')):
    doc=src/'README.md'
    [block]=[b for b in re.findall(r'(?ms)^~~~sh\n(.*?)^~~~'.replace('~',chr(96)),doc.read_text()) if 'compare.py' in b]
    [version]=set(re.findall(r'0\.1\.\d+',(src/'compare.py').read_text()))
    archive=Path('in')/f'jmax-{version}-x86_64-unknown-linux-gnu.tar.gz'
    assert digest(archive)==pins[archive.name]
    with tempfile.TemporaryDirectory(dir='.') as d:
        root=Path(d).resolve()/'study'
        shutil.copytree(src,root)
        exe=root/'jmax'
        with tarfile.open(archive) as tar:
            [binary]=[m for m in tar if m.isfile() and Path(m.name).name=='jmax']
            exe.write_bytes(tar.extractfile(binary).read())
        exe.chmod(0o755)
        def run(*args):
            subprocess.run(args,cwd=root,check=True,timeout=240)
        def reference(path,*flags):
            for command in (['Rscript','--vanilla'],['octave-cli','-qf','--no-history']):
                script='reference.R' if command[0]=='Rscript' else 'reference.m'
                run('docker','run','--rm','--pull=never','--network','none','--read-only','--cap-drop','ALL',
                    '--user',f'{os.getuid()}:{os.getgid()}','--tmpfs','/tmp:rw,nosuid,size=128m','--memory=768m',
                    '--cpus=1','--pids-limit=80','-e','HOME=/tmp','-v',str(root)+':/study','-w','/study/'+path,
                    'sha256:f5f254722b35d489de4a41d32a3cad3d1c6bee94ae3c7dcdd8cfc63615d0a469',*command,'/study/'+script,*flags)
        for mode in ('generate','check'): run('python','dataset.py',mode,'fixture')
        reference('fixture','--write')
        run('python','dataset.py','reverse','fixture')
        run('python','compare.py',exe)
        reference('exports/octave.h5')
        result=root/'dataset-results.json'
        data=json.loads(result.read_text())
        assert data['binary']==digest(exe) and data['pairs']
        receipts.append(dict(doc=str(doc),digest=hashlib.sha256(block.encode()).hexdigest(),
                             version=version,binary=digest(exe),artifact=digest(result),pairs=len(data['pairs'])))
        print('PASS',src,version,flush=True)
Path('datasets.json').write_text(json.dumps(receipts,indent=2)+'\n')

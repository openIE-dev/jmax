"""Run pinned guide sequences on Linux. Select a family in a disposable checkout."""
import tempfile,shutil,hashlib,os,re,sys,subprocess,tarfile,json
from pathlib import Path
if not __debug__: raise RuntimeError('assertions required')
kind=sys.argv[1]
driver={'inference':'verify_inference.py','models':'verify_models.py','streaming':'verify_query.py','exchange':'reference.py'}[kind]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
checks={name:digest for digest,name in (l.split() for l in Path('archives.sha256').read_text().splitlines())}
records=[]
for src in sorted(Path('examples').glob(kind+'*')):
    with tempfile.TemporaryDirectory(dir='.') as d:
        base=Path(d).resolve()/'study'
        shutil.copytree(src,base)
        [pin]=set(re.findall(r'0\.1\.\d+',(base/driver).read_text()))
        [name]=[s for s in checks if s.startswith('jmax-'+pin+'-')]
        a=Path('in',name)
        assert sha(a)==checks[name]
        exe=base/'jmax'
        with tarfile.open(a) as archive:
            [m]=[m for m in archive if m.isfile() and Path(m.name).name=='jmax']
            exe.write_bytes(archive.extractfile(m).read())
        exe.chmod(0o700)
        def cmd(*args,stdout=None):
            subprocess.run(args,cwd=base,stdout=stdout or sys.stderr,timeout=210,check=True)
        def r(name):
            cmd('docker','run','--rm','--pull=never','--network','none','--read-only','--cap-drop','ALL',
                '--user',f'{os.getuid()}:{os.getgid()}','--tmpfs','/tmp:rw,nosuid,size=128m','--memory=768m','--cpus=1','--pids-limit=80',
                '-e','HOME=/tmp','-v',str(base)+':/work','-w','/work','sha256:24ee12bbc4adc5da0aafab82e825138e1abe141d709241273e047439fd45b323','Rscript','--vanilla',name)
        if kind!='exchange' and kind!='models':cmd(sys.executable,'-B',driver,exe)
        if kind=='inference':
            with (base/'indices.txt').open('wb') as out:cmd(sys.executable,'-B','resample.py',stdout=out)
            r('replicates.R')
            artifact='inference-results.json'
            cmd(sys.executable,'-B',driver,exe,artifact)
            assert json.loads((base/artifact).read_text())['replicates']==sha(base/'replicates.txt')
        elif kind=='models':
            r('reference.R')
            cmd(sys.executable,'-B',driver,exe,'--save')
            cmd(sys.executable,'-B','render.py',os.environ['CHROMIUM_PATH'])
            artifact='models-results.json'
        elif kind=='exchange':
            cmd('uv','run','--python','3.12','--no-project','--with','pyarrow==19.0.1','python',driver,exe,'--save','results.json')
            artifact='results.json'
        else:
            cmd(sys.executable,'-B','measure.py',exe)
            artifact='query-results.json'
        assert json.loads((base/artifact).read_text())
        [block]=[b for b in re.findall(r'(?ms)^```sh\n(.*?)^```',(src/'README.md').read_text()) if driver in b]
        records.append(dict(doc=str(src/'README.md'),digest=hashlib.sha256(block.encode()).hexdigest(),binary=sha(exe),
                          version=pin,artifact=sha(base/artifact),driver=sha(src/driver)))
        print('PASS',src,pin,flush=True)
Path(kind+'.json').write_text(json.dumps(records,indent=2)+'\n')

"""Run the four multi-step native guides on their own pinned Linux versions."""
import hashlib,json,shlex,shutil,subprocess,sys,tarfile,tempfile,re
from pathlib import Path
if not __debug__:raise ValueError('enable assertions')
def sha(b):return hashlib.sha256(b).hexdigest()
pins={name:h for h,name in (l.split() for l in Path('archives.sha256').read_text().splitlines())}
rows=[]
for version,folder,index in [('17','matrix',0),('21','stations',1),('30','domains',0),('31','domains_031',0)]:
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        src=Path('examples')/folder
        copy=root/src
        shutil.copytree(src,copy)
        doc=(src/'README.md').read_text()
        blocks=re.findall(r'(?ms)^```\w*\n(.*?)^```',doc)
        block=blocks[index]
        filename=f'jmax-0.1.{version}-x86_64-unknown-linux-gnu.tar.gz'
        archive=Path('in')/filename
        assert sha(archive.read_bytes())==pins[filename]
        with tarfile.open(archive) as t:
            [file]=[f for f in t if f.isfile() and Path(f.name).name=='jmax']
            exe=root/'jmax'
            exe.write_bytes(t.extractfile(file).read())
            exe.chmod(0o700)
        assert subprocess.check_output([exe,'--version']).strip().decode()=='jmax 0.1.'+version
        results=[]
        cwd=root if folder=='matrix' else copy
        for line in block.splitlines():
            args=shlex.split(line,comments=True)
            if not args:continue
            if args[0]=='jmax':
                assert args[1] in ('run','eval')
                cmd=[exe,*args[1:]]
            else:
                assert args[0]=='python3' and args[1] in ['examples/matrix/verify.py','verify_stations.py']
                assert args[2]=='$(command -v jmax)'
                cmd=[sys.executable,args[1],exe,*args[3:]]
            out=subprocess.check_output(cmd,cwd=cwd,timeout=120)
            assert out.strip()
            if args[1]=='eval':json.loads(out)
            if args[0]=='python3':assert b'PASS' in out and json.loads((cwd/args[-1]).read_text())
            results.append(sha(out))
        assert len(results)=={'matrix':3,'stations':2}.get(folder,5)
        rows.append(dict(doc=str(src/'README.md'),block=sha(block.encode()),engine=sha(exe.read_bytes()),outputs=results))
print(json.dumps(rows,indent=2))

"""Repeat archived examples with documented export flags inside a read-only container."""
import hashlib, json, re, subprocess, sys, tarfile, tempfile
from pathlib import Path
if not __debug__: raise ValueError("enable assertions")
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
rows=[]
with tempfile.TemporaryDirectory() as tmp:
    binaries={}
    for line in Path("archives.sha256").read_text().splitlines():
        digest,name=line.split()
        version=name.split("-")[1]
        a=Path("in",name)
        assert sha(a)==digest
        exe=Path(tmp,version)
        with tarfile.open(a) as archive:
            [member]=[m for m in archive if m.isfile() and Path(m.name).name=="jmax"]
            exe.write_bytes(archive.extractfile(member).read())
        exe.chmod(0o700)
        assert subprocess.check_output([exe,'--version']).strip()==('jmax '+version).encode()
        binaries[version]=exe
    for family,tags in [('seasonal',['','_028','_029','_030','_031']),('precision',['','_030','_031'])]:
        for tag in tags:
            base=Path('examples',family+tag).resolve()
            readme=base/'README.md'
            script=base/f'verify_{family}.py'
            [pin]=set(re.findall(r'0\.1\.\d+',script.read_text()))
            suffix='' if family=='seasonal' else ' precision-results.json\npython3 report.py precision-results.json study.html'
            block=f'python3 {script.name} "$(command -v jmax)" --save{suffix}\n'
            assert block in readme.read_text()
            with tempfile.TemporaryDirectory() as d:
                def run(*args):
                    subprocess.run([sys.executable,"-B",*args],cwd=d,timeout=80,check=True,stdout=sys.stderr)
                run(script,binaries[pin],'--save',*(['precision-results.json'] if family=='precision' else []))
                result=Path(d,family+'-results.json')
                assert json.loads(result.read_text())
                if family=='precision':
                    run(base/'report.py',result.name,'study.html')
                    artifact=Path(d,'study.html')
                    assert '<html' in artifact.read_text().lower()
                else:
                    artifact=Path(d,'forecast.svg')
                    assert '<svg' in artifact.read_text()
                rows.append(dict(page=str(readme.relative_to(Path.cwd())),block=hashlib.sha256(block.encode()).hexdigest(),
                    version=pin,driver=sha(script),output=sha(result),artifact=sha(artifact)))
print(json.dumps(rows,indent=2))

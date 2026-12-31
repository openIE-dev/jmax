"""Execute the introductory script, shipped file and interactive calculation offline."""
import hashlib,json,re,sys,tempfile,subprocess,os
from pathlib import Path
if not __debug__: raise RuntimeError("enable assertions")
exe=Path(sys.argv[1]).resolve()
root=Path.cwd()
readme=Path('README.md').read_text().split('## Hello, JMax',1)[1].split('## ',1)[0]
blocks=re.findall(r'(?ms)^\x60{3}(?:jmax|bash)\n(.+?)^\x60{3}',readme)
assert len(blocks)==3
assert blocks[1].split('#')[0].strip()=='jmax run examples/hello/hello.jm'
assert blocks[2].strip()=='jmax'
def sha(b): return hashlib.sha256(b).hexdigest()
with tempfile.TemporaryDirectory() as d:
    os.chdir(d)
    Path('example.jm').write_text(blocks[0])
    entry=Path('examples/hello/hello.jm')
    entry.parent.mkdir(parents=True)
    entry.write_bytes((root/entry).read_bytes())
    def call(*args,payload=b''):
        p=subprocess.run([exe,*args],input=payload,timeout=20,capture_output=True,env=dict(PATH='',HOME=d,TMPDIR=d))
        assert p.returncode==0 and not p.stderr,p.stderr[:120]
        return p.stdout.decode().strip()
    for f in ['example.jm',entry]:assert float(call('run',f))==5
    assert re.search(r'\b42\b',call(payload=b'6*7\nexit\n'))
    print(json.dumps(dict(binary=sha(exe.read_bytes()),blocks=[sha(b.encode()) for b in blocks],determinant=5,repl=42),indent=2))

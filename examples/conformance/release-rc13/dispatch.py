"""Replay additional JMax guides with a release binary and compare the isolated result."""
from pathlib import Path
import hashlib,subprocess,sys,re,os,tempfile,json
if not __debug__:raise RuntimeError("assertions required")
binary=Path(sys.argv[1]).resolve()
root=Path("examples/conformance/development").resolve()
def sha(b):return hashlib.sha256(b).hexdigest()
if sha(binary.read_bytes()) not in ("2fd74b344a97551d390bc8cb91be4426a6fe3a2199fad337260f0726521f6faf",
                                   "26c451e58ba06f53170b63f3112116cec733b535d58b4d767f1965d0e15c02b5"):
    raise ValueError("select the verified release executable")
def block(folder,n):
    path=root/folder/'README.md'
    s=re.findall(r'(?ms)^\x60{3}\w*\n(.*?)^\x60{3}',path.read_text())[n-1]
    seen[str(path.relative_to(Path.cwd()))+"#"+str(n)]=sha(s.encode())
    return s
replies=[]
seen={}
with tempfile.TemporaryDirectory() as temp:
    home=Path(temp)
    def verify(code,expected):
        (home/'example.jm').write_text(code)
        pair=[]
        for mode in [[],['--isolate','--input','example.jm','--']]:
            p=subprocess.run([binary,*mode,'run','example.jm'],cwd=home,env=dict(PATH=temp,HOME=temp,TMPDIR=temp),
                             capture_output=True,timeout=30)
            if expected is None:
                assert p.returncode!=0 and (b'isolated command failed or was refused' if mode else b'positive') in p.stderr and not p.stdout,(p.stderr,p.stdout)
                pair.append('rejected')
            else:
                assert p.returncode==0,(p.stdout,p.stderr)
                value=json.loads(p.stdout)
                assert value==expected,(value,expected)
                pair.append(value)
        replies.append(pair)
    verify(block('',1),[12,12])
    verify(block('closures',1),[2,2,9.5,6.5])
    verify(block('closures',2),6)
    verify(block('format',4),[[7,10],[15,22]])
    assert block('assertions',1).splitlines()==['jmax run ratio.jm','jmax run valid.jm']
    for file,answer in [('ratio',None),('valid',4)]:
        verify((root/'assertions'/(file+'.jm')).read_text(),answer)
print(json.dumps(dict(binary=sha(binary.read_bytes()),blocks=seen,pairs=replies),indent=2))

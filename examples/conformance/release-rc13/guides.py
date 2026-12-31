"""Replay reviewed example blocks in new directories, with no shell evaluation."""
import hashlib,json,os,re,shlex,shutil,subprocess,sys,tempfile
from pathlib import Path
exe=Path(sys.argv[1]).resolve()
def sha(data):return hashlib.sha256(data).hexdigest()
approved={
    "hello#1": "a2f29c19d28e393ceabe2e50794a0b3010635c22ed8b56a0b1aa1e0440512149",
    "linear-algebra#1": "e8e31162f38b211d86c05c349eccd136193a0b8c6eb6d82ce3874c0d498ef896",
    "linear-algebra#2": "d61bc1d0826294d6c59bd9794fffed8413f6b24641a211515ffd24c2141133ec",
    "plotting#1": "4e85a9912863ea07cd3ea50eb86f699b5155995a19da8de0f91822d4c74aeb9d",
    "energy#1": "db512df467e0aa769df74f26fb211efe3b1517798f85c1acfb54e64a0a4f369c",
    "links#1": "db512df467e0aa769df74f26fb211efe3b1517798f85c1acfb54e64a0a4f369c",
    "marker#1": "0ddf2e5c5eb33de22559bd016ef385f09e0b22f18d63837e5a362812f4b778c4",
    "mesh#1": "cb438ca76bd72e95210b1f409b2a81cc30f2ce5ce9d1dea4273080f69d8db6da",
    "modem#1": "d41457c8221b7ec1866b4a5d3d6ad151f9219fb1efc0ebaa3e44ea8b0d011c80",
    "signal-processing#1": "0d30174b6423a0ca3e6ffa69bd9842c7e8999a56e7cdfa2ce079f95bdbc77660",
    "conformance/development/format#3": "5fd6c25f8d28c9baa8e19bc609b77075037d45881e872880fe1acf02981aca09",
    "conformance/isolation-v1#1": "7a137ab1d13b99412ec06f68b3ab91517d519588b8a95073bb101da2f42adb25",
    "conformance/mcp-limits-v1#1": "cf97e32c94a2307c55a8b5992da13b8de885286c48e07ce513b345a42e7a1521",
    "conformance#3": "4baaeae54d3590eb3aa5aaa9d1fad2a808502dec3d81e6155828ea1736a869b2",
    "conformance#4": "1d95ab174b4bb3d8394ac3acb1e66e1a0e3e0d6a0d3c7a937cdb09f95b5f8f71"
}
results=[]
for key,pin in approved.items():
    name,index=key.rsplit('#',1)
    directory=Path('examples')/name
    path=directory/'README.md'
    block=re.findall(r'(?ms)^\x60{3}\w*\n(.*?)^\x60{3}',path.read_text())[int(index)-1]
    if sha(block.encode())!=pin:raise ValueError(key)
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        cwd=root/directory
        shutil.copytree(directory,cwd,ignore=shutil.ignore_patterns('__pycache__','.git'))
        if name in ['hello','linear-algebra','plotting']:cwd=root
        report=dict(doc=str(path),block=pin,commands=[])
        for line in block.splitlines():
            if not line or line.startswith('#'):continue
            args=shlex.split(line.replace('"$(command -v jmax)"','/path/to/jmax'))
            dest=None
            if '>' in args:
                dest=cwd/args[-1]
                args=args[:-2]
            args=[str(exe) if a=='/path/to/jmax' else a for a in args]
            if args[0]=='python3':args[0]=sys.executable
            if args[0]=='jmax':args[0]=str(exe)
            proc=subprocess.run(args,cwd=cwd,env=dict(HOME=tmp,TMPDIR=tmp,PATH=str(exe.parent)+os.pathsep+os.environ['PATH']),
                                capture_output=True,timeout=180)
            if dest:dest.write_bytes(proc.stdout)
            report['commands'].append(dict(exit=proc.returncode,output=sha(proc.stdout)))
            if proc.returncode:
                print(key,proc.stderr[-450:],file=sys.stderr)
                break
        results.append(report)
print(json.dumps(dict(binary=sha(exe.read_bytes()),results=results),indent=2))

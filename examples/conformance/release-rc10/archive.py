"""Archived release checks. Run inside the disconnected container in archive.sh."""
import hashlib,json,re,subprocess,sys,tempfile,tarfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(driver):
    versions=set(re.findall(r'0\.1\.\d+',driver.read_text()))
    args=[sys.executable,"-B",driver]
    if driver.name!="verify_catalog.py":
        assert len(versions)==1,(driver,versions)
        args.append(binaries[next(iter(versions))])
    with tempfile.TemporaryDirectory() as work:
        p=subprocess.run(args,cwd=work,capture_output=True,timeout=200,text=True)
    if p.returncode:
        print(driver,p.stderr[-280:],file=sys.stderr)
    return dict(driver=str(driver.relative_to(root)),sha256=sha(driver),pin=sorted(versions),exit=p.returncode,
                output=hashlib.sha256(p.stdout.encode()).hexdigest())
if not __debug__:raise ValueError("assertions required")
root=Path.cwd()
binaries={}
for line in Path("archives.sha256").read_text().splitlines():
    digest,name=line.split()
    a=root/"in"/name
    assert digest==sha(a),name
    version=name.split("-")[1]
    binary=Path("/tmp")/("jmax-"+version)
    with tarfile.open(a) as t:
        [member]=[m for m in t if m.isfile() and Path(m.name).name=="jmax"]
        binary.write_bytes(t.extractfile(member).read())
    binary.chmod(0o700)
    assert subprocess.check_output([binary,"--version"]).decode().strip()=="jmax "+version
    binaries[version]=binary
drivers=sorted((root/"examples").glob("*/verify*.py"))
with ThreadPoolExecutor(2) as pool:
    records=list(pool.map(run,drivers))
print(json.dumps(dict(versions=list(binaries),drivers=records),indent=2))
assert len(binaries)==15 and len(records)>=80 and all(not r["exit"] for r in records)

"""Replay deterministic limit boundaries in a single thread. Use only synthetic operands."""
from pathlib import Path
import hashlib,json,os,subprocess,sys,tempfile
exe=Path(sys.argv[1]).resolve()
if not __debug__ or subprocess.check_output([exe,'--version']).strip()!=b'jmax 0.1.34-rc.12':
    raise ValueError("expected rc.12 and assertions")
def call(*args,env=None,stdin=b''):
    p=subprocess.run([exe,*args],env=env,input=stdin,timeout=30,capture_output=True)
    assert b'PRIVATE_SAMPLE' not in p.stdout+p.stderr
    return p
def isolated(args,flags=(),data=b''):
    return call('--isolate',*flags,'--',*args,stdin=data)
def reject(p,reason):
    assert p.returncode==2 and not p.stdout and reason in p.stderr,(p.returncode,p.stderr[:140])
def threshold(args,kind,upper):
    reason,exitcode={'WORK':(b'work budget',78),'DEPTH':(b'depth budget',79)}[kind]
    def run(n):
        e=dict(os.environ,RAYON_NUM_THREADS="1")
        e['JMAX_'+kind+'_LIMIT']=str(n)
        p=call(*args,env=e)
        if p.returncode==0: return True
        assert p.returncode==exitcode and reason in p.stderr,(args,kind,n,p.returncode,p.stderr[:100])
        return False
    lo,hi=0,upper
    assert run(hi)
    while hi-lo>1:
        mid=(lo+hi)//2
        if run(mid):hi=mid
        else:lo=mid
    assert lo>1
    for _ in range(3):
        assert not run(lo) and run(hi)
    flags=['--'+kind.lower(),str(lo)]
    if args[0]=="notebook":flags+=["--input","window.jmnb"]
    reject(isolated(args,flags),reason)
    flags[1]=str(hi)
    assert isolated(args,flags).returncode==0
    return hi
source=Path(__file__).resolve().with_name("window.jmnb").read_bytes()
with tempfile.TemporaryDirectory() as d:
    os.chdir(d)
    Path('window.jmnb').write_bytes(source)
    args=['notebook','window.jmnb','--json','--fresh']
    raw=call(*args)
    assert raw.returncode==0 and raw.stdout and all(json.loads(x)["ok"] for x in raw.stdout.splitlines())
    result={k:threshold(args,k,n) for k,n in [('WORK',10000000),('DEPTH',256)]}
    flags=['--input','window.jmnb','--output-bytes']
    n=len(raw.stdout)
    reject(isolated(args,flags+[str(n-1)]),b'output budget')
    passed=isolated(args,flags+[str(n)])
    assert passed.returncode==0 and passed.stdout==raw.stdout
print(json.dumps(dict(binary=hashlib.sha256(exe.read_bytes()).hexdigest(),thresholds=result,
    repeats=3,output_boundary=n,source=hashlib.sha256(source).hexdigest()),indent=2))

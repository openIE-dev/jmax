"""Time the real guide, compare figures, and locate the precise sparse work boundary."""
import hashlib,json,os,sys,subprocess,tempfile,time
from pathlib import Path
from xml.etree import ElementTree
if not __debug__:raise ValueError("enable assertions")
old,new=[Path(x).resolve() for x in sys.argv[1:3]]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
report=dict(binaries=[sha(old),sha(new)],cavity=[],limits=[])
with tempfile.TemporaryDirectory() as tmp:
    dest=Path(tmp)/"field.svg"
    def run(exe,n,workers,budget=None):
        if dest.exists():dest.unlink()
        env=dict(PATH=tmp,HOME=tmp,TMPDIR=tmp,NO_COLOR="1")
        if workers:env['RAYON_NUM_THREADS']=str(workers)
        if budget:env['JMAX_WORK_LIMIT']=str(budget)
        args=[exe,'stokes','--n',str(n),'--out',dest.name]
        if n==48:args+=['--reynolds','200']
        start=time.monotonic_ns()
        p=subprocess.run(args,env=env,cwd=tmp,capture_output=True,timeout=120)
        t=time.monotonic_ns()-start
        if p.returncode==78 and budget:
            assert p.stderr.endswith(b"execution work budget exceeded\n")
            return None
        assert p.returncode==0,(p.returncode,p.stderr[:150])
        if n==48:assert b"Picard 18 iters (converged)" in p.stdout+p.stderr
        assert ElementTree.parse(dest).getroot().tag.endswith('svg')
        return dict(workers=workers,ns=t,svg=sha(dest))
    for w in (None,1,4):
        result=run(new,48,w)
        print("Cavity",w,result,flush=True)
        report["cavity"].append(result)
    assert len({r['svg'] for r in report["cavity"]})==1
    # The reduced system has 2*19^2 + 21^2 - 1 = 1162 rows, above the Rayon threshold.
    reference=run(old,20,1)
    low,high=0,64000000000
    while low+1<high:
        mid=(low+high)//2
        if run(new,20,1,mid):high=mid
        else:low=mid
    for w in (None,1,2,4):
        for repeat in range(2):
            assert run(new,20,w,low) is None
            result=run(new,20,w,high)
            assert result['svg']==reference['svg']
            report['limits'].append(dict(**result,accepted=high,rejected=low))
    Path('solver.json').write_text(json.dumps(report,indent=2)+'\n')
    print("PASS exact threshold",high)

"""Check deterministic dense work debits across real, isolated Linux executables."""
from pathlib import Path
import hashlib, json, subprocess, tempfile
from json_limits import exe

prior=Path('jmax19').resolve()
def sha(binary):
    return hashlib.sha256(binary.read_bytes()).hexdigest()
assert sha(prior)=='2235da140db367ddf8488e658401116d0cebcc3b80ff1b5dda1a406c48ef4f3d'
cases={
    'trace(matmul(ones(48,48),ones(48,48)))': 0,
    'trace(matmul(ones(49,50),ones(50,49)))': 49*50*49,
    'trace(inv(eye(8)))': 2*8**3,
    'trace(chol(eye(9)))': 9**3,
    'solve(eye(3),[1,2,3])': 3**3+3**2,
    'eig(eye(5))': 2*5**3,
    'qr(ones(7,3))': 7*3*3+7*7*3,
    'svd(eye(4))': 2*4**3,
}

def measure(binary,source,home):
    def run(n):
        p=subprocess.run([binary,'--isolate','--work',str(n),'--','eval',source],
            cwd=home,env={'PATH':'','HOME':home,'LANG':'C'},capture_output=True,timeout=15)
        if p.returncode==2 and not p.stdout and b'work budget' in p.stderr:
            return None
        assert p.returncode==0 and p.stdout and not p.stderr,(source,n,p.returncode,p.stdout[:80],p.stderr[:120])
        return p.stdout
    low,high=0,1_000_000
    output=run(high)
    assert output is not None
    while high-low>1:
        n=(low+high)//2
        if run(n) is None:
            low=n
        else:
            high=n
    assert run(high)==output and run(high-1) is None and run(high)==output
    return high,output

report={}
with tempfile.TemporaryDirectory() as home:
    for source,debit in cases.items():
        old,a=measure(prior,source,home)
        new,b=measure(exe,source,home)
        print(source,old,new,new-old,flush=True)
        assert a==b and new-old==debit,(source,new-old,debit)
        report[source]=dict(before=old,after=new,charge=debit,reply=hashlib.sha256(b).hexdigest())
Path('dense.json').write_text(json.dumps(report,indent=2)+'\n')

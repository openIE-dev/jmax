"""Exercise six numeric blocks using only parsed CLI arguments in an isolated job."""
import hashlib,json,math,re,shlex,subprocess,sys,tempfile
from pathlib import Path
if not __debug__:raise ValueError("assertions required")
exe=Path(sys.argv[1]).resolve()
doc=Path(sys.argv[2])
answers={"quad":[2,.4,.68],"root":[.7390851332151607,math.sqrt(2),None],
    "interp":[.75,0,None],"scalar":[math.gamma(-.5),math.erfc(3),None],"minimize":[16],"ode":[.5]}
receipts={}
for block in re.findall(r"(?ms)^\x60{3}sh\n(.+?)^\x60{3}",doc.read_text()):
    lines=[s for s in block.splitlines() if s.startswith("jmax ")]
    if not lines:continue
    kind=shlex.split(lines[0])[1]
    if kind not in answers:continue
    assert kind not in receipts and len(lines)==len(answers[kind])
    trials=[]
    with tempfile.TemporaryDirectory() as work:
        if kind=="interp":
            assert block.startswith(r"printf 'x,y\n0,0\n1,1\n2,0\n' > samples.csv")
            Path(work,"samples.csv").write_text("x,y\n0,0\n1,1\n2,0\n")
        for line,target in zip(lines,answers[kind]):
            args=shlex.split(line)[1:]
            assert args[0]==kind and args[-1]=="--json"
            opts=["--input","samples.csv"] if kind=="interp" else []
            p=subprocess.run([exe,*args],cwd=work,capture_output=True,timeout=15)
            q=subprocess.run([exe,"--isolate",*opts,"--",*args],cwd=work,capture_output=True,timeout=60)
            data=json.loads(p.stdout)
            if target is None:
                assert p.returncode==q.returncode==2 and data["ok"] is False and data["error"] and not q.stdout
            else:
                assert p.returncode==q.returncode==0 and data==json.loads(q.stdout)
                if kind=="ode":
                    assert data["events"]==[data["final"]] and abs(data["final"][0]*1000-math.log(2))<1e-6
                    value=data["final"][1]
                elif kind=="root":value=data["root"]
                else:value=data["value"]
                if kind=="minimize":assert math.dist(data["x"],[.6,.8])<1e-6
                assert math.isclose(value,target,rel_tol=1e-7,abs_tol=1e-10),(kind,value,target)
            trials.append(dict(command=line,status=p.returncode,isolated=q.returncode))
    receipts[kind]=dict(block=hashlib.sha256(block.encode()).hexdigest(),trials=trials)
assert receipts.keys()==answers.keys()
print(json.dumps(dict(binary=hashlib.sha256(exe.read_bytes()).hexdigest(),results=receipts),indent=2))

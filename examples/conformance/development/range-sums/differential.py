"""Compare complete numeric/error replies for generated sums with a reference binary."""
import hashlib,json,random,subprocess,sys
from pathlib import Path
seed=124113
rng=random.Random(seed)
samples=[]
for i in range(96):
    scale=rng.uniform(-1,1)
    terms=["k","1.0","(k*0.1)","(k/2)","(k+3)", "(-0.75)"]
    for depth in range(4):
        left,right=rng.choices(terms,k=2)
        terms.append(rng.choice([f"sin({left})",f"sqrt(abs({left}))",
                      f"cos({left})",f"exp(sin({left}))",f"(({left})*({right}))",
                      f"(({left})-({right}))",f"(({left})+({right}))",
                      f"(({left})/({right}))",f"(({left})^2.0)"]))
    for expr in terms[-4:]:
        samples.append(f"sum(({expr})*{scale:.15f} for k in 1..={rng.randrange(1,250)})")
samples.extend([
    "sum(k for k in 1..=2200000)",
    "sum(k*0.25 for k in 1..=2000000)",
    "sum(k*0.25 for k in 1..=2000001)",
    "sum(k*0.25 for k in 1..=1300000) + sum(k*0.75 for k in 1..=700001)",
    "sum(k/2 for k in 1..=51)",
    "sum(k/0 for k in 1..=4)",
    "sum(1.0/(k-1.0) for k in 1..=10)",
    "sum(k*0.25 for k in 1..=20 if k>6)",
    "sum(k*0.25 for k in [3,5,6])",
    "sum(k*0.25 for k in 5..=1)",
    "sum(k*1.0 for k in 9007199254740991..=9007199254740995)",
    "let scale = 1.5\nsum(k*scale for k in 1..=19)",
    "let scale = 2.5\nsum(k*scale for k in 1..=19)",
    "sum(sin(k*0.25) for k in 1..=32768)",
    "sum(k*0.125 for k in 1..=5)"
])
def evaluate(exe):
    src="".join(json.dumps({"op":"replace","source":s})+"\n" for s in samples)
    out=subprocess.check_output([exe,"session","--json"],input=src,text=True,timeout=90)
    replies=[json.loads(line) for line in out.splitlines()]
    if len(replies)!=len(samples):
        raise ValueError(len(replies))
    return replies
a,b=map(evaluate,sys.argv[1:])
for s,x,y in zip(samples,a,b,strict=True):
    if x!=y:
        raise ValueError((s,x,y))
ok=sum(row.get("ok",False) for row in a)
if ok<360 or ok>len(a)-4 or not a[-1]["ok"]:
    raise ValueError((ok,a[-1]))
print(json.dumps(dict(seed=seed,cases=len(a),ok=ok,errors=len(a)-ok,source_hash=hashlib.sha256(json.dumps(samples).encode()).hexdigest(),
     response_hash=hashlib.sha256(json.dumps(a,sort_keys=True).encode()).hexdigest(),binary_hashes=[hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in sys.argv[1:]]),indent=2))

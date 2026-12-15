"""Independent energy audit with integer micro-watt-hours and rational scores."""
from copy import deepcopy
from tempfile import TemporaryDirectory
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
from generate import generate

if not __debug__:
    raise SystemExit("Enable assertions for verification.")

def harvest():
    # Independently calculate matched-load current in mA and dissipated power in uW.
    for src, start, pct in [(0,1500,80),(1,500,70),(2,500,20),(3,18,30)]:
        for level in (-1,0,1):
            power = [(20+4*level)**2*5,(100+20*level)**2//10,
                     4000+800*level,20+4*level][src]
            yield F(power*pct*(10+level),1000) if power>=start else F(0)

def simulate(storage, panel, rate, winter, interruption):
    capacity = storage*1000
    charge = initial = capacity*3//4
    low = charge
    earned = leaked = spilled = work = 0
    served = []
    hours = range(8,16) if winter else range(6,18)
    for day,hour in product(range(14),range(24)):
        capacity -= 1
        if hour in hours and not (interruption and 5<=day<8):
            incoming = panel//2 if winter else panel
            charge += incoming
            earned += incoming
        if charge>capacity:
            spilled += charge-capacity
            charge = capacity
        loss = min(charge,1+charge//1000)
        leaked += loss
        charge -= loss
        demand = 60*(2+rate)
        served.append(charge>=demand)
        if served[-1]:
            work += demand
            charge -= demand
        low = min(charge,low)
    assert initial+earned==leaked+spilled+charge+work
    autonomy = next((i for i,x in enumerate(served[120:192]) if not x),72)
    reports = rate*sum(served)
    efficiency = F(reports*1024*2500,(work+leaked)*9)
    return [12+storage//2+panel//250,autonomy,efficiency,served.count(False),
            reports,low,charge,earned,work,leaked,spilled]

choices = list(product([8,16,32],[500,1000,2000],[1,2,4]))
def audit(rows):
    assert [r["cell"] for r in rows]==[2,5,7,9,11,13] and all(r["ok"] for r in rows)
    errors = {}
    def match(name,a,b):
        assert len(a)==len(b)
        diff = max(abs(F(v)-w) for v,w in zip(a,b))
        assert diff<F(1,10**8), (name,float(diff))
        errors[name] = max(errors.get(name,0),float(diff))
    sources = list(harvest())
    match("harvest",rows[0]["result"]["numeric"],sources)
    match("harvest",rows[0]["figures"][0]["data"][1],sources[1::3])
    for row,(event,cold) in zip(rows[1:5],product([False,True],repeat=2)):
        match("storage",row["result"]["numeric"],simulate(16,1000,2,cold,event))
    matrix = {m["name"]:m["numeric"] for m in rows[-1]["variables"]}
    scores = []
    for i,(size,panel,rate) in enumerate(choices):
        vector = simulate(size,panel,rate,True,True)
        match("design",matrix["d"+str(i)],vector)
        cost,uptime,bits,brownouts = vector[:4]
        score = F(uptime,180)+bits*F(7,80000)+F(36-cost,72)
        scores.append(score if rate>=2 and brownouts<=36 else F(0))
    axis,values = rows[-1]["figures"][0]["data"]
    assert axis==list(range(1,28))
    match("ranking",values,scores)
    top = max(scores)
    winners = [i for i,score in enumerate(scores) if abs(score-top)<F(1,10**9)]
    assert top>0 and sum(bool(v) for v in scores)>=2
    first = winners[0]
    s,p,r = choices[first]
    match("ranking",rows[-1]["result"]["numeric"],
          [top,len(winners),first+1,s,F(p,1000),r]+simulate(s,p,r,True,True)[:4])
    return [errors[name] for name in ("harvest","storage","design","ranking")]

if __name__=="__main__":
    exe = Path(sys.argv[1]).resolve()
    book = Path(__file__).with_name("energy.jmnb")
    assert book.read_bytes()==generate().encode()
    for label,path in [("JMax",exe),("Notebook",book),("Reference",Path(__file__)),("Generator",book.with_name("generate.py"))]:
        print(label,"SHA256",sha256(path.read_bytes()).hexdigest())
    for mode in ("fresh","incremental"):
        cmd = [exe,"notebook",book,"--json"]+(["--fresh"] if mode=="fresh" else [])
        rows = [json.loads(x) for x in subprocess.check_output(cmd,timeout=120).splitlines()]
        print("PASS energy",mode,*audit(rows))
        print("Sources",*rows[0]["result"]["numeric"])
        print("Brownouts",*(x["result"]["numeric"][3] for x in rows[1:5]))
        print("Winner",*rows[-1]["result"]["numeric"])
        for group,cell,index in [("harvest",0,0),("storage",4,9),("ranking",5,2)]:
            bad = deepcopy(rows)
            bad[cell]["result"]["numeric"][index]+=1
            try:
                audit(bad)
            except AssertionError as err:
                assert group in str(err),err
            else:
                raise AssertionError("altered result accepted")
        print("PASS",mode,"12 source bounds, 4 seasons/outages, 27 designs and 3 altered results rejected")

    with TemporaryDirectory() as folder:
        trial = Path(folder)/"impossible.jmnb"
        content = json.loads(book.read_bytes())
        cell = content["cells"][12]
        assert cell["source"].count("/300.0")==1
        cell["source"] = cell["source"].replace("/300.0","/337.0")
        content["cells"] = [cell]
        trial.write_text(json.dumps(content))
        raw = subprocess.check_output([exe,"notebook",trial,"--json","--fresh"],timeout=120)
        only = json.loads(raw)
        assert only["ok"] and only["result"]["numeric"]==[0]*10
        assert only["figures"][0]["data"][1]==[0]*27
        print("PASS impossible service constraint gives no design and no tie")

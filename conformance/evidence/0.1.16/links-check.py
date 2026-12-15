"""Compare path budgets to linear ratios and enumerate all stopping events."""
from copy import deepcopy
from fractions import Fraction as F
from hashlib import sha256
import json
import math
import subprocess
from pathlib import Path
import sys
from generate import generate

if not __debug__:
    raise SystemExit("Enable assertions for verification.")

def inverse_gain(distance,hz):
    wavelength = 299792458/hz
    return (4*math.pi*distance/wavelength)**2

def factor(db):
    return 10**(db/10)

ratio = [inverse_gain(1500,915e6)*factor(12),
         inverse_gain(1300,2.4e9)*factor(2),
         *[inverse_gain(km*1000,2e9)*factor(3) for km in (550,20200,35786)],
         inverse_gain(10,915e6)*factor(54.2),
         1500**2*factor(1.8),
         (1.02/0.05)**2*factor(4.5)]
allowed = [120,115,165,185,185,110,75,47]
stress = [9,10,5,5,5,25,12,30]
margins = [10*math.log10(factor(d)/loss) for d,loss in zip(allowed,ratio)]
adverse = [10*math.log10(factor(d-e)/loss) for d,e,loss in zip(allowed,stress,ratio)]

# Inputs in microseconds, milliwatts, microjoules and probabilities per thousand.
spec = [(2560,120,300,880,20,299792458),(128,650,1000,980,100,299792458),
        (128000,2400,40000,750,50,1500),(1100000,2400,40000,930,50,1500),
        (F(64,5),320,100,999,1,200000000)]
def events(profile):
    us,mw,uj,success,blocked,speed = profile
    p,b = F(success,1000),F(blocked,1000)
    cases = [(3,0,b),(3,0,(1-b)*(1-p)**3)]
    for attempt in (1,2,3):
        cases.append((attempt,16,(1-b)*p*(1-p)**(attempt-1)))
    assert sum(x[2] for x in cases)==1
    average = sum(n*q for n,bits,q in cases)
    payload = sum(bits*q for n,bits,q in cases)
    energy = average*(uj+F(us*mw,1000))/1000000
    return dict(air=F(us,1000000),tries=average,ok=payload/16,joules=energy,
                bits=payload,per_j=payload/energy,latency=F(us,1000000)+F(100,speed))

def compare(rows):
    assert [r["cell"] for r in rows]==[3,5] and all(r["ok"] for r in rows)
    path,link = rows
    def check(a,b,tag):
        assert len(a)==len(b)
        errors = [abs(x-float(y)) for x,y in zip(a,b)]
        assert all(x<1e-9 for x in errors),tag
        return max(errors)
    a = check(path["result"]["numeric"],margins,"path")
    b = check(path["figures"][0]["data"][1],adverse,"stress")
    m = {x["name"]:x["numeric"] for x in link["variables"]}
    expected = list(map(events,spec))
    e = [check(m[k],[p[k] for p in expected],k) for k in expected[0]]
    e.append(check(link["figures"][0]["data"][1],m["ok"],"plotted probability"))
    e.append(check(link["result"]["numeric"],m["per_j"],"efficiency"))
    return max(a,b),max(e)

if __name__=="__main__":
    binary = Path(sys.argv[1]).resolve()
    book = Path(__file__).with_name("links.jmnb")
    assert book.read_bytes()==generate().encode()
    for label,path in [("JMax",binary),("Notebook",book),("Reference",Path(__file__)),("Generator",book.with_name("generate.py"))]:
        print(label,"SHA256",sha256(path.read_bytes()).hexdigest())
    for mode in ("fresh","incremental"):
        cmd = [binary,"notebook",book,"--json"]+(["--fresh"] if mode=="fresh" else [])
        lines = subprocess.check_output(cmd,timeout=60).splitlines()
        rows = [json.loads(line) for line in lines]
        print("PASS links",mode,*compare(rows))
        print("Nominal",*rows[0]["result"]["numeric"])
        print("Stressed",*rows[0]["figures"][0]["data"][1])
        m = {x["name"]:x["numeric"] for x in rows[1]["variables"]}
        for key in events(spec[0]):
            print(key,*m[key])
        for key in ("stress","joules","ok"):
            broken = deepcopy(rows)
            if key=="stress":
                broken[0]["figures"][0]["data"][1][4]+=1
            else:
                value = next(x["numeric"] for x in broken[1]["variables"] if x["name"]==key)
                value[3]*=0.99
            try:
                compare(broken)
            except AssertionError as err:
                assert str(err)==key,err
            else:
                raise AssertionError("alteration accepted")
        print("PASS",mode,"16 margins, 35 service values and 3 alterations rejected")

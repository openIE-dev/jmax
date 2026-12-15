"""Exact synthetic controls for reversible Smith coordinates and bounded power."""
from fractions import Fraction as F
import json


def norm2(values):
    return sum(x*x for x in values)


def lift(x):
    q = norm2(x)
    return [2*v/(1+q) for v in x]+[(1-q)/(1+q)]


def inverse(y):
    if len(y)<2 or norm2(y)!=1 or y[-1]==-1:
        raise ValueError("No unique finite preimage")
    return [v/(1+y[-1]) for v in y[:-1]]


def pack(x):
    return [str(v) for v in x]


def controls():
    # Frequency, real/imaginary reflection, nominal magnitude, incident mW, disk radius.
    rows = [
        (701, -3, 4, 5, 20, 1),
        (715, -6,-8,10,  5, 2),
        (755,  0, 0, 0,  4, 3),
        (830,  3,-4, 5, 80, 6),
        (860,  8, 6,10,  0, 0),
        (915, 12, 5,13, 60, 2),
        (972,  0,20,20,100, 1),
        (990,  0,25,25,  8, 7),
        (999,  0,-1, 1, 50, 0),
    ]
    out=[]
    for f,a,b,m,p,e in rows:
        u,v,r,t = (F(x,20) for x in (a,b,m,e))
        assert u*u+v*v==r*r
        point = [u,v,F(f-850,150),F(p,100)]
        low,high = max(0,r-t),r+t
        power = [p*(1-z*z) for z in (high,r,low)]
        assert power[0]<=power[1]<=power[2]
        for x in (point[:2],point):
            assert inverse(lift(x))==x
        out.append(dict(mhz=f, incident_mw=p, gamma=pack([u,v]),radius=str(t),
                        sphere=pack(lift(point[:2])), sphere4=pack(lift(point)),
                        net_mw=pack(power)))
    assert out[2]["sphere"]==["0","0","1"] and out[2]["net_mw"]==["391/100","4","4"]
    assert out[6]["net_mw"]==["-41/4","0","39/4"]
    assert out[7]["net_mw"][1]=="-9/2"
    vectors=[]
    for n in (1,2,3,4,8,12,32):
        for scale in (F(0), F(1,19), F(4), F(10**12)):
            x=[scale*(i+1)*(-1)**i for i in range(n)]
            y=lift(x)
            assert inverse(y)==x
            vectors.append(dict(input=pack(x),lifted=pack(y)))
    for bad in ([],[F(1)],[F(0),F(-1)],[F(1),F(1)]):
        try:
            inverse(bad)
        except ValueError:
            continue
        raise AssertionError("Invalid projection accepted")
    return dict(schema="jmax.smith.controls.v1", rows=out, vectors=vectors)


if __name__=="__main__":
    print(json.dumps(controls(),indent=2,sort_keys=True))

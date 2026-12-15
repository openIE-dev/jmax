"""Replay the Studio example's exported CSV against exact fractions."""
from fractions import Fraction as F
import csv
from math import isclose
from pathlib import Path
import sys
from reference import controls, inverse, lift

def check(path):
    with path.open(newline="",encoding="utf-8") as source:
        reader=csv.reader(source)
        header=next(reader)
        rows=list(reader)
    expected=controls()["rows"]
    if len(rows)!=len(expected) or header!="sample,frequency_hz,incident_w,real,imaginary,radius,net_min_w,net_w,net_max_w,x,y,z,center_hz,span_hz,scale_w,s0,s1,s2,s3,s4".split(","):
        raise ValueError("Expected a complete Smith power example CSV")
    for i,(row,control) in enumerate(zip(rows,expected),1):
        hz,w=control["mhz"]*10**6,F(control["incident_mw"],1000)
        point=[*map(F,control["gamma"]),F(hz-850000000,149000000),10*w]
        projected=lift(point)
        if inverse(projected)!=point:
            raise ValueError("Projection reference failed")
        target=[i,hz,w,*point[:2],F(control["radius"]),*(F(n)/1000 for n in control["net_mw"]),
                *map(F,control["sphere"]),850000000,149000000,F(1,10),*projected]
        if len(row)!=len(target):
            raise ValueError(f"Sample {i} has the wrong number of fields")
        for name,actual,wanted in zip(header,row,target):
            if not isclose(float(actual),float(wanted),rel_tol=2e-13,abs_tol=2e-13):
                raise ValueError(f"Sample {i}, {name} differs from {wanted}")
    print(f"PASS {path.name} · 9 samples × 20 fields")

if __name__=="__main__":
    check(Path(sys.argv[1]))

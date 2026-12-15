"""Evaluate evidence without accepting a successful exit or display string as a number."""
import json,math,sys
from pathlib import Path

def same(expected,observed,tol):
    if type(expected)==list:
        return (type(observed)==list and len(expected)==len(observed)
                and all(same(x,y,tol) for x,y in zip(expected,observed)))
    return type(observed) in (int,float) and math.isfinite(observed) and abs(expected-observed)<=tol

def status(control,report):
    if "error" in report:return "Rejected"
    return "Matched" if same(control["expected"],report.get("numeric"),control.get("atol",1e-12)) else "Mismatch"

def compare(folder):
    def read(name):return json.loads((folder/(name+".json")).read_text())
    cases=read("controls")
    table={}
    for name in ["native","browser","next-native","next-browser"]:
        data=read(name)
        if set(data)!=set(cases):raise ValueError("Incomplete cases on "+name)
        for key,case in cases.items():
            table.setdefault(key,{})[name]=status(case,data[key])
    return table

if __name__=="__main__":
    table=compare(Path(sys.argv[1]))
    for mode in next(iter(table.values())):
        print(mode,sum(t[mode]=="Matched" for t in table.values()),"of",len(table),
              "mismatch",[k for k,t in table.items() if t[mode]=="Mismatch"])
    print("Newly matched",[k for k,r in table.items() if r["native"]!="Matched" and r["next-native"]=="Matched"])
    for k,r in table.items():
        if r['native']!=r['browser'] or r['next-native']!=r['next-browser']:raise ValueError(k)
        if r["native"]=="Matched" and r["next-native"]!="Matched":raise ValueError(k)
    for k in "clamp matmul dot norm transpose trace tr zeros ones eye identity".split():
        if table[k]["next-native"]!="Matched":raise ValueError(k)

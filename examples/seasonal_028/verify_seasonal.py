"""Replay the held-out nlme comparison on a native JMax 0.1.28 binary."""
import csv
from hashlib import sha256
import json
from math import isclose, sqrt
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

ROOT = Path(__file__).parent
WINDOWS = [(50, 1, 7200, 0.90), (67, 2, 7200, 0.95), (84, 2, 14400, 0.99)]


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def readings():
    with (ROOT/"receiver.csv").open(newline="") as source:
        return [(int(r["time"]), None if r["mw"] == "NA" else float(r["mw"])) for r in csv.DictReader(source)]


def request(train, times, harmonics, half, level):
    return dict(schema="jmax.seasonal.v1", time=[t for t, _ in train], values=[v for _, v in train],
                at=times, period_seconds=86400, half_life_seconds=half, harmonics=harmonics, level=level)


def cases():
    rows = readings()
    for cut, k, half, level in WINDOWS:
        held = rows[cut:cut+6]
        yield request(rows[:cut], [t for t, _ in held], k, half, level), [v for _, v in held]


def scores(rows, actual):
    err = [abs(r["mean"]-y) for r, y in zip(rows, actual, strict=True)]
    contained = [r["lower"] <= y <= r["upper"] for r, y in zip(rows, actual)]
    return [sum(err)/len(err), sqrt(sum(e*e for e in err)/len(err)), sum(contained)/len(err)]


def compare(runs):
    ref = ROOT/"seasonal-reference.txt"
    if not ref.exists():
        ref = ROOT/"reference.txt"
    expected = dict(line.split("\t") for line in ref.read_text().splitlines()[2:])
    check(len(expected)==24 and len(runs)==3, "forecast inventory")
    count = 0
    for i, ((doc, actual), run) in enumerate(zip(cases(),runs,strict=True), 1):
        check(run["input"] == doc, "training data or forecast times changed")
        result = run["output"]
        check(result["schema"]=="jmax.seasonal.result.v1","schema")
        check(all(result[key]==doc[key] for key in ("period_seconds","half_life_seconds","level","harmonics")), "settings")
        observed = [t for t,v in zip(doc["time"],doc["values"]) if v is not None]
        check((result["n"],result["missing"],result["origin"],result["last_observed"],result["df"]) ==
              (len(observed),len(doc["time"])-len(observed),observed[0],observed[-1],len(observed)-2-2*doc["harmonics"]), "fit metadata")
        rows = result["predictions"]
        check([r["time"] for r in rows]==doc["at"] and all(r["se"]>0 and r["lower"]<r["mean"]<r["upper"] for r in rows),"bounds or times")
        check(scores(rows,actual)==run["scores"], "held-out scores")
        fields = dict(n=[result["n"]], beta=result["coefficients"], sigma=[result["sigma"]], scores=run["scores"])
        for field in ("mean","se","lower","upper"):
            fields[field] = [r[field] for r in rows]
        for key,values in fields.items():
            for x,y in zip(values,map(float,expected[f"{i}.{key}"].split(",")),strict=True):
                check(type(x) in (float,int) and isclose(x,y,rel_tol=1e-9,abs_tol=1e-9),(i,key,x,y))
                count += 1
    check(count==103, "reference value count")


def check_svg(doc, result, svg):
    root=ElementTree.fromstring(svg)
    obs=root.find(".//*[@id='observations']")
    future=root.find(".//*[@id='forecast']")
    points=[(t,v) for t,v in zip(doc["time"],doc["values"]) if v is not None]
    rows=result["predictions"]
    start=doc["time"][0]
    span=doc["at"][-1]-start
    lo=min([v for t,v in points]+[r["lower"] for r in rows])
    hi=max([v for t,v in points]+[r["upper"] for r in rows])
    def x(t):
        return 88+830*(t-start)/span
    def y(v):
        return 338-250*(v-lo)/(hi-lo)
    def near(actual, expected):
        check(abs(float(actual)-expected)<1e-5, "plot coordinate")
    for circle,(t,v) in zip(obs,points,strict=True):
        check(circle.tag.endswith("circle"), "missing observation")
        near(circle.get("cx"),x(t))
        near(circle.get("cy"),y(v))
    check(len(future)==2*len(rows),"plot horizon")
    for i,r in enumerate(rows):
        bar,point=future[2*i:2*i+2]
        px,bottom,top=re.fullmatch(r"M([0-9.]+) ([0-9.]+) V([0-9.]+)",bar.get("d")).groups()
        near(px,x(r["time"]))
        near(bottom,y(r["lower"]))
        near(top,y(r["upper"]))
        near(point.get("cx"),x(r["time"]))
        near(point.get("cy"),y(r["mean"]))


def replay(exe, save):
    check(subprocess.check_output([exe,"--version"],text=True).strip()=="jmax 0.1.28","wrong binary")
    binary=sha256(exe.read_bytes()).hexdigest()
    runs=[]
    with TemporaryDirectory() as tmp:
        path=Path(tmp)/"input.json"
        out=Path(tmp)/"output.json"
        plot=Path(tmp)/"plot.svg"
        def run(doc, *extra, valid=True):
            path.write_text(doc if isinstance(doc,str) else json.dumps(doc))
            p=subprocess.run([exe,"forecast",path,"--model","seasonal",*extra],capture_output=True,timeout=30)
            if valid:
                check(p.returncode==0,p.stderr)
                return json.loads(p.stdout)
            check(p.returncode!=0 and not p.stdout and p.stderr,"invalid request returned output")
        doc=next(cases())[0]
        for edit in (dict(schema="v0"),dict(time=[]),dict(values=[None]*50),dict(at=[]),
                     dict(at=[doc["time"][-1]]),dict(at=[*doc["at"],doc["at"][0]]),
                     dict(time=sorted(doc["time"],reverse=True)),dict(half_life_seconds=0),
                     dict(harmonics=0),dict(period_seconds=1),dict(level=1),dict(unused=1)):
            run(dict(doc,**edit),"--out",out,"--plot",plot,valid=False)
            check(not out.exists() and not plot.exists(),"partial output")
        run(json.dumps(doc).replace('"schema":','"schema":"x","schema":'),valid=False)
        run(doc,"--steps","4",valid=False)
        plot.write_text("original")
        run(doc,"--plot",plot,"--out",out,valid=False)
        check(plot.read_text()=="original" and not out.exists(),"plot overwrite or incomplete rollback")
        plot.unlink()
        run(doc,"--plot",out,"--out",out,valid=False)
        check(not out.exists(),"colliding outputs")
        for doc,actual in cases():
            result=run(doc,"--out",out,"--plot",plot)
            check(json.loads(out.read_bytes())==result,"JSON export")
            svg=plot.read_bytes()
            check_svg(doc,result,svg)
            out.unlink()
            plot.unlink()
            runs.append(dict(input=doc,output=result,scores=scores(result["predictions"],actual)))
        check(json.loads((ROOT/"window.json").read_bytes())==runs[-1]["input"],"example changed")
        # The unobserved rows at the end of the last window must not affect the correlation.
        t,v=zip(*[(t,v) for t,v in zip(doc["time"],doc["values"]) if v is not None])
        compact=run(dict(doc,time=t,values=v))
        check(compact==dict(result,missing=0),"removing missing rows changed fit")
        path.write_text("".join(f"{i%5+i/3}\n" for i in range(40)))
        for model in ("ar","arima","hw"):
            subprocess.run([exe,"forecast",path,"--model",model,"--out",out],capture_output=True,check=True,timeout=30)
            check(len(out.read_text().splitlines())==10,"legacy steps")
            out.unlink()
    compare(runs)
    if save:
        Path("seasonal-results.json").write_text(json.dumps(dict(version="0.1.28",binary=binary,runs=runs),indent=2)+"\n")
        Path("forecast.svg").write_bytes(svg)
    print("PASS 3 seasonal windows, 103 R values, SVG, 16 rejections and 3 legacy models",binary)


if __name__=="__main__":
    replay(Path(sys.argv[1]).resolve(),sys.argv[2:]==["--save"])

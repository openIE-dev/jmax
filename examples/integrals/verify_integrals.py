"""Independent rational and numerical checks for JMax 0.1.31."""
from argparse import ArgumentParser
from copy import deepcopy
from fractions import Fraction as Q
from hashlib import sha256
from math import factorial
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import subprocess

VERSION = "0.1.31"
BAD = [
    "integrate(exp(x*x),x,0,oo)", "integrate(exp(a*x),x,-oo,oo)",
    "integrate(exp(-x),x,0,2)", "integrate(1/x,x,0,oo)",
    "integrate(x^33*exp(-x),x,0,oo)", "integrate(x^-1*exp(-x),x,0,oo)",
    "integrate(exp(a*b*x),x,0,oo)", "integrate(exp(x/x),x,0,oo)",
    "integrate(exp(a*abs(x-x)),x,-oo,oo)", "integrate(exp(abs(x))*abs(x-1),x,-oo,oo)",
    "integrate(exp(-x)*exp(x),x,0,oo)", "integrate(x/x*exp(-x),x,0,oo)",
]


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def controls():
    raw = Path(__file__).with_name("pulse.json").read_bytes()
    check(sha256(raw).hexdigest() == "b2d3dd836f22b0ecd84e2aa10d8c036af2b27a4bcc4ddb7df7733dff3719c548", "reference digest")
    rows = json.loads(raw)["cases"]
    for i, row in enumerate(rows):
        n, a, b = row["exponent"], row["coefficient"], row["center"]
        dist = f"abs(t-({b}))"
        w = f"{dist}^{n}*" if n else ""
        yield f"pulse-{i:02}", f"integrate({w}exp(({a})*{dist}),t,-oo,oo)", row


EXTRA = {
    "half": "integrate(exp(a*x),x,0,oo)",
    "affine": "integrate(t^3*exp((2-3*k)*t),t,0,oo)",
    "symbolic": "integrate(abs(t-b)^2*exp(a*abs(t-b)),t,-oo,oo)",
    "translation": "integrate(abs(t-19)^2*exp(-2*abs(t-19)),t,-oo,oo)",
    "polynomial": "integrate(t^2*exp(-abs(t-3)),t,-oo,oo)",
    "odd": "integrate(t*exp(abs(t)),t,-oo,oo)",
    "balance": "integrate(t*exp(-abs(t)),t,-oo,oo)",
    "mixture": "integrate((2*t^2+1)*exp(-2*t),t,0,oo)",
}


def inspect(row, got):
    n, a = row["exponent"], Q(row["coefficient"])
    weight = ["0"]*n+["1"]
    rate = [str(a)] if a else []
    check(got["bounds"] == ["-oo", "oo"] and got["variable"] == "t" and
          got["parameter"] is None and got["center"] == row["center"] and
          got["rate"] == rate, "coordinates")
    check(got["status"] == row["status"] and got["condition"] == {"always":a < 0}, "condition")
    branches = got["branches"]
    steps = got["steps"]
    check(len(branches) == 2, "split")
    for i, side in enumerate(["left", "right"]):
        direction = 2*i - 1
        b = branches[i]
        check(b == dict(side=side, region=["below_center","at_or_above_center"][i],
            distance=["center - coordinate","coordinate - center"][i],
            coordinate=["center - distance","center + distance"][i], jacobian=direction,
            reverse_bounds=i == 0, weight=weight), "piecewise substitution")
        check(steps[i] == dict(rule="substitute", input=b,
              output=dict(bounds=["0","oo"], weight=weight, rate=rate)), "substitution record")
        for u in (Q(0), Q(1,3), Q(17,4)):
            t = Q(got["center"]) + direction*u
            d = abs(t - Q(row["center"]))
            check(d == u and sum(Q(c)*u**j for j,c in enumerate(b["weight"])) == d**n, "substitution value")
    check(steps[2] == dict(rule="tail_convergence", input=dict(highest_nonzero_degree=n,
          rate=rate,require_each_tail=True), output={"always":a < 0}), "limit")
    if a >= 0:
        check(len(steps) == 3 and not {"terms","exact","decimal"}.intersection(got), "divergent answer")
        return
    check(len(steps) == n+5, "step count")
    for i in range(n+1):
        first = dict(lower="0",upper="oo",rate_negative=True)
        params = dict(previous_order=i-1,previous_factor=str(factorial(i-1)),multiplier=i) if i else first
        check(steps[i+3] == dict(rule="integration_by_parts" if i else "exponential_limit",
            input=params, output=dict(order=i,factor=str(factorial(i)),negative_rate_power=i+1)), "recurrence")
    terms = [dict(factor=str(2*factorial(n)),negative_rate_power=n+1)]
    check(got["terms"] == terms and steps[-1] == dict(rule="sum_moments",input=["0"]*n+["2"],output=terms), "total")
    expected = Q(row["exact"])
    check(Q(got["exact"]) == expected == 2*factorial(n)/(-a)**(n+1), "rational result")
    check(abs(Q(got["decimal"])-expected) <= abs(expected)*Q("5e-80"), "decimal")
    check(all(abs(Q(row[side])*2-expected)<=abs(expected)*Q("1e-72") for side in ("left","right")), "quadrature")


def validate(data):
    check(data["version"] == VERSION and data["rejected"] == BAD and data["corruptions"] == 9,
          "missing negative tests")
    rows = data["results"]
    cases = list(controls())
    check(len(cases)==30 and set(rows) == set(EXTRA).union(c[0] for c in cases), "case inventory")
    for key,expr,ref in cases+[(k,v,None) for k,v in EXTRA.items()]:
        r = rows[key]
        check(r["schema"]=="jmax.precision.v1" and r["method"]=="exponential_moments_v1" and
              r["kind"]=="integral" and r["input"]==expr and r["digits"]==80, key)
        if ref:
            inspect(ref,r)
    for key,var,comparison,bound,factor,order in [
        ("half","a","lt","0","1",1), ("affine","k","gt","2/3","6",4),
        ("symbolic","a","lt","0","4",3)]:
        r = rows[key]
        check(r["status"]=="conditional" and r["otherwise"]=="divergent" and
              r["condition"] == dict(variable=var,relation=comparison,bound=bound) and
              r["terms"] == [dict(factor=factor,negative_rate_power=order)], key)
    check(rows["symbolic"]["center"]=="b" and rows["affine"]["rate"]==["2","-3"], "parameters")
    check(rows["odd"]["status"]=="divergent" and "exact" not in rows["odd"], "principal value")
    for key,value in [("balance","0"),("translation","1/2"),("polynomial","22"),("mixture","1")]:
        check(rows[key]["exact"] == value and rows[key]["status"]=="finite", key)


def main():
    parser=ArgumentParser()
    parser.add_argument("exe",type=Path)
    parser.add_argument("--save",type=Path)
    args=parser.parse_args()
    exe=args.exe.resolve()
    def run(*argv,good=True):
        p=subprocess.run([exe,*argv],capture_output=True,timeout=15)
        check(p.returncode==0 if good else (p.returncode==1 and not p.stdout and b"error" in p.stderr),
              str(argv) + " " + p.stderr.decode(errors="replace"))
        return p.stdout
    check(run("--version").decode().strip()=="jmax "+VERSION,"version")
    out=dict(version=VERSION,binary=sha256(exe.read_bytes()).hexdigest(),results={},rejected=[],corruptions=0)
    with TemporaryDirectory() as tmp:
        path=Path(tmp)/"calculation.json"
        for key,expr in [(k,e) for k,e,_ in controls()]+list(EXTRA.items()):
            raw=run("eval","--digits","80",expr)
            out["results"][key]=json.loads(raw)
            path.write_bytes(raw)
            check(json.loads(run("replay-integral",path,"--expect",expr))["matched"],"replay")
        r=out["results"]["pulse-25"]
        for edit in (lambda v:v["branches"].pop(),lambda v:v["condition"].update(always=False),
                     lambda v:v["steps"].pop(3), lambda v:v["steps"][0]["input"].update(jacobian=1),
                     lambda v:v["steps"][4]["output"].update(factor="7"),
                     lambda v:v.update(exact="0"),lambda v:v.update(status="divergent")):
            bad=deepcopy(r)
            edit(bad)
            path.write_text(json.dumps(bad,sort_keys=True,separators=(",",":")))
            run("replay-integral",path,"--expect",r["input"],good=False)
            out["corruptions"]+=1
        path.write_bytes(raw)
        run("replay-integral",path,"--expect",r["input"],good=False)
        path.write_bytes(b"x"*524289)
        run("replay-integral",path,"--expect",expr,good=False)
        out["corruptions"]+=2
    for expr in BAD:
        run("eval",expr,good=False)
        out["rejected"].append(expr)
    check(json.loads(run("eval",EXTRA["polynomial"]))["exact"]=="22","default evaluation")
    check(b"exp" in run("eval","integrate(exp(a*x),x)"),"antiderivative")
    validate(out)
    if args.save:
        with args.save.open("x",encoding="utf-8") as f:
            json.dump(out,f,indent=2,sort_keys=True)
    print("PASS integrals 38 replays, 12 unsupported inputs and 9 altered records",out["binary"])


if __name__=="__main__":
    main()

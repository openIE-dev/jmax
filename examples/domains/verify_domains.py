"""Replay real algebra on a native JMax 0.1.30 build with the standard library."""
from argparse import ArgumentParser
from fractions import Fraction as Q
from pathlib import Path
import ast
import hashlib
import json
import operator
import subprocess

VERSION = "0.1.30"
BASE = Path(__file__).resolve().parent
BAD = [
    "reduce_real(x,x,approx)", "reduce_real(1/(x-x),x,eq)", "reduce_real(y,x,eq)",
    "reduce_real(x^13,x,gt)", "reduce_real(x,x,le,closed(2,1))", "refine_real(0^0,x)",
    "refine_real(sin(x),x)", "refine_real(x,x,unknown)", "solve_system(x*y,x+y,x,y,a)",
    "solve_system(x,y,x,x,a)", "solve_system(x/a,y,x,y,a)", "solve_system(x,y,x,y)",
    "solve(x/x-1,x)", "solve((x-1)^2/(x-1),x)", "solve(x*(1/x)-1,x)", "solve(0/x,x)",
]


def controls():
    raw = (BASE / "domains.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != "c654a69910d6e52862db292d999a8ffb1a133001c3ddc7b6ce939675cb062083":
        raise ValueError("reference changed")
    ref = json.loads(raw)
    for row in ref["rational"]:
        f = f'({row["numerator"]})/({row["denominator"]})'.replace("**", "^")
        if row["case"] == "identity":
            f = "x/x-1"
        condition = {"positive": "positive", "window": "closed(-2,2)",
                     "excluded-isolated": "nonnegative"}.get(row["case"], "real")
        yield row["case"], f'reduce_real({f},x,{row["relation"]},{condition})', row
    for i, row in enumerate(ref["functions"]):
        f = row["expression"].replace("Abs(x)", "sqrt(x^2)")
        yield f"function-{i}", f'refine_real({f},x,{row["assumption"]})', row
    for row in ref["systems"]:
        yield row["case"], "solve_system(" + ",".join(row["equations"]) + ",x,y,a)", row


def exact(text, **variables):
    """Evaluate the pinned integer-arithmetic controls without running source."""
    ops = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
           ast.Div: operator.truediv, ast.Pow: operator.pow}

    def visit(t):
        if isinstance(t, ast.Constant) and type(t.value) is int:
            return Q(t.value)
        if isinstance(t, ast.Name):
            return variables[t.id]
        if isinstance(t, ast.UnaryOp) and isinstance(t.op, ast.USub):
            return -visit(t.operand)
        if isinstance(t, ast.BinOp):
            return ops[type(t.op)](visit(t.left), visit(t.right))
        raise ValueError(text)
    return visit(ast.parse(text, mode="eval").body)


def check(ok, label):
    if not ok:
        raise ValueError("invalid real result for " + label)


def ratio(obj, x):
    def poly(p):
        check(type(p) is list and len(p) <= 13, "degree")
        return sum((Q(v)*x**i for i, v in enumerate(p)), Q(0))
    check(obj["denominator"][-1] == "1", "normalized fraction")
    return poly(obj["numerator"]) / poly(obj["denominator"])


def substitute(row, branch, a, free):
    if branch["kind"] == "unique":
        pair = [ratio(v, a) for v in branch["values"]]
        check(pair == [exact(s, a=a) for s in row["values"]], row["case"])
        x, y = pair
    elif len(branch["free"]) == 2:
        check(branch["free"] == ["x", "y"], "free plane")
        x, y = free, free**2
    else:
        v = branch["dependent"]
        check({v, *branch["free"]} == {"x", "y"}, "line")
        dep = ratio(branch["offset"], a) + free * ratio(branch["slope"], a)
        x, y = (dep, free) if v == "x" else (free, dep)
    check(all(exact(eq, x=x, y=y, a=a) == 0 for eq in row["equations"]), row["case"])


def validate(data):
    cases = list(controls())
    check(len(cases) == 30 and set(data["results"]) == {c[0] for c in cases}, "inventory")
    check(data["version"] == VERSION and data["rejected"] == BAD and data["recovery"] == "x = 6", "recovery")
    samples = [Q(n, 3) for n in range(-24, 25)]
    for label, expr, ref in cases:
        got = data["results"][label]
        check(got["schema"] == "jmax.precision.v1" and got["input"] == expr and
              got["kind"] == expr.split("(")[0] and got["algebraic"] == {}, label)
        if "solution" in ref:
            check(got["variable"] == "x" and got["assumption"] == ref["assume"] and
                  got["domain"] == ref["domain"] and got["relation"] == ref["relation"] and
                  got["solution"] == ref["solution"] and got["operation"] == "rational", label)
            for x in samples:
                d = exact(ref["denominator"], x=x)
                if d:
                    check(ratio(got["argument"], x) == exact(ref["numerator"], x=x)/d, label)
        elif "refined" in ref:
            op, poly = {"Abs(x)": ("abs", ["0","1"]), "x": ("rational", ["0","1"]),
                        "-x": ("negate", ["0","1"]), "sqrt(x - 2)": ("sqrt", ["-2","1"]),
                        "log(x + 1)": ("log", ["1","1"]), "1/sqrt(x - 1)": ("inverse_sqrt", ["-1","1"])}[ref["refined"]]
            check(got["variable"] == "x" and got["domain"] == ref["domain"] and got["operation"] == op
                  and got["argument"] == {"numerator": poly, "denominator": ["1"]}, label)
        else:
            check(got["variables"] == ["x","y"] and got["parameter"] == "a", label)
            unique, *other = got["branches"]
            check(unique["kind"] == "unique" and unique["when"] == ref["unique"], label)
            points = {e["point"]: e["kind"] for e in ref["exceptions"]}
            seen = set()
            for branch in other:
                for left, right, lc, rc in branch["when"]:
                    check(left == right and lc and rc and left not in seen and
                          points[left] == branch["kind"], label)
                    seen.add(left)
                    if branch["kind"] == "infinite":
                        for free in (Q(-2), Q(0), Q(3,2)):
                            substitute(ref, branch, Q(left), free)
            check(seen == set(points), label)
            for a in samples:
                if str(a) not in points:
                    substitute(ref, unique, a, None)


def main():
    parser = ArgumentParser()
    parser.add_argument("binary", type=Path)
    parser.add_argument("--save", type=Path)
    args = parser.parse_args()
    exe = args.binary.resolve()
    def run(*argv):
        return subprocess.run([exe,*argv], text=True, encoding="utf-8", capture_output=True, timeout=12)
    check(run("--version").stdout.strip() == "jmax " + VERSION, "version")
    data = dict(version=VERSION, binary=hashlib.sha256(exe.read_bytes()).hexdigest(), results={}, rejected=[])
    for label, expr, ref in controls():
        p = run("eval",expr)
        check(p.returncode == 0, expr+" "+p.stderr)
        data["results"][label] = json.loads(p.stdout)
    for expr in BAD:
        p = run("eval",expr)
        check(p.returncode == 1 and not p.stdout and "error" in p.stderr, expr)
        data["rejected"].append(expr)
    p = run("eval","solve(x/(1+1)-3,x)")
    check(p.returncode == 0, "recovery")
    data["recovery"] = p.stdout.strip()
    validate(data)
    if args.save:
        with args.save.open("x", encoding="utf-8") as out:
            json.dump(data,out,indent=2,sort_keys=True)
    print("PASS domains 30 controls, 16 rejections and recovery", data["binary"])


if __name__ == "__main__":
    main()

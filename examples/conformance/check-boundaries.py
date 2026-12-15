"""Check the supplied JMax executable using mpmath, exact knots and analytic solutions."""
import hashlib, json, math, pathlib, subprocess, sys, tempfile
import mpmath as mp

mp.mp.dps = 80
exe = pathlib.Path(sys.argv[1]).resolve()
print("JMax", hashlib.sha256(exe.read_bytes()).hexdigest(), "mpmath", mp.__version__, "digits", mp.mp.dps)
counts = {}
errors = {}
negatives = 0

def inputs(args):
    return [("data.csv" if isinstance(a, pathlib.Path) else str(a)) for a in args]

def run(*args, reject=False):
    global negatives
    result = subprocess.run([str(exe), *map(str, args), "--json"], capture_output=True, text=True, timeout=8)
    assert result.returncode == (2 if reject else 0), (args, result)
    value = json.loads(result.stdout)
    assert value["ok"] is (not reject), (args, result)
    if reject:
        assert value.get("error") and set(value) == {"ok", "error"}, (args, value)
        negatives += 1
        scenario = dict(args=inputs(args), error=value["error"], status=2)
        if args[0]=="interp":
            scenario["input"]=args[1].read_text()
        print("REJECT", json.dumps(scenario, sort_keys=True))
    return value

def check(ref, *args, tol=5e-12, **fields):
    got = run(*args)
    key = args[0]
    y = got["root" if key == "root" else "value"]
    assert all(got[k] == v for k,v in fields.items()), (args, fields, got)
    if key == "root":
        assert abs(got["residual"]) <= 1e-12
    err = float(abs(mp.mpf(y)-ref) / max(1, abs(ref)))
    assert math.isfinite(y) and err <= tol, (args, y, ref, err, tol)
    print("CHECK", json.dumps(dict(args=inputs(args), value=y, reference=str(ref), scaled=err,
                                   tolerance=tol, fields=fields), sort_keys=True))
    counts[key] = counts.get(key, 0) + 1
    errors[key] = max(errors.get(key, 0), err)

for expr, ref in [("1/sqrt(x)", 2), ("log(x)", -1), ("exp(-x*x)", mp.sqrt(mp.pi)*mp.erf(1)/2)]:
    check(ref, "quad", expr, "--tol", "1e-10", tol=1e-10)
check(mp.mpf("0.4"), "quad", "sign(x-0.3)", "--breaks", "0.3", segments=2)
check(mp.mpf("-0.4"), "quad", "sign(x-0.3)", "--breaks", "0.3", "--from", 1, "--to", 0, segments=2)
check(mp.mpf("0.68"), "quad", "abs(x-0.2)+abs(x-0.8)", "--breaks", "0.8,0.2", segments=3)
check(mp.mpf(1)/3, "quad", "x*x", "--method", "gl")
check(mp.mpf(1)/3, "quad", "x*x", "--method", "simpson")
for args in [("1/(x-0.5)",), ("1/x",), ("x","--breaks","0.3,0.3"), ("x","--breaks",1),
             ("x","--method","bad"), ("sqrt(-x)",), ("x","--tol",0), ("x","--method","gl","--points",0)]:
    run("quad", *args, reject=True)
with tempfile.TemporaryDirectory() as tmp:
    data = pathlib.Path(tmp)/"data.csv"
    data.write_text("x,y\n2,0\n1,1\n0,0\n")
    for method, left, right in [("linear",0.5,0.5), ("nearest",1,0), ("spline",0.6875,0.6875), ("pchip",0.75,0.75)]:
        for x,y in [(-0.01,0),(0,0),(0.5,left),(1,1),(1.5,right),(2,0),(2.01,0)]:
            check(y,"interp",data,"--method",method,"--at",x,clamped=x<0 or x>2)
        for x in (-0.001, 2.001):
            run("interp", data, "--method",method,"--at",x,"--outside","error",reject=True)
    for row in ["0,1", "abc", "NaN,4","3,inf","3,,5","3,4,5"]:
        data.write_text("0,1\n1,2\n"+row+"\n")
        run("interp", data, "--at",1,reject=True)
for k in (0,-1,-4,-12):
    for step in (-2**-35, 2**-35):
        x = k + step
        for fn,ref in [("gamma",mp.gamma),("lgamma",lambda a:mp.log(abs(mp.gamma(a)))),("digamma",mp.digamma)]:
            check(ref(mp.mpf(x)),"scalar",fn+"(x)","--at",x)
    for fn in ("gamma","lgamma","digamma"):
        run("scalar",fn+"(x)","--at",k,reject=True)
for expr, ref in [("erf(1.5)",mp.erf(1.5)),("erfc(3)",mp.erfc(3)),("beta(2,3)",mp.beta(2,3))]:
    check(ref,"scalar",expr)
for bad in ["erf(1,2)","1/0","min(0,sqrt(-1))","sqrt(x)","1; 2"]:
    run("scalar",bad,reject=True)
check(mp.sqrt(2),"root","x*x-2",1, method="newton")
check(mp.sqrt(2),"root","x*x-2","--bracket",0,2, method="bisection")
check(mp.findroot(lambda z:mp.cos(z)-z,1),"root","cos(x)-x","--bracket",0,1)
check(-2,"root","x+2","--bracket",-2,1)
check(1,"root","sqrt(x)-1","--bracket",0,4)
check(mp.erfinv(mp.mpf("0.5")),"root","erf(x)-0.5","--bracket",0,2)
for bad in [("1/x","--bracket",-1,1),("1/(x-0.31)","--bracket",0,1),
            ("sign(x-0.31)","--bracket",0,1),("x*x+1","--bracket",-1,1),
            ("x*x+1",0),("x","--bracket",1,-1)]:
    run("root", *bad, reject=True)
assert counts=={"quad":8,"interp":28,"scalar":27,"root":6} and negatives==45
print("PASS boundary comparisons", counts, "rejections", negatives)
print("Maximum scaled errors", errors)

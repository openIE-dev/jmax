"""Independent exact and high-precision controls for JMax H04."""
from pathlib import Path
import json

import mpmath as mp
import sympy as s


def run():
    x = s.Symbol("x", real=True)
    w = s.Symbol("w", positive=True)
    t = s.Symbol("t", nonnegative=True)
    q = s.Rational
    results = {}
    # Only fixed expressions constructed below are evaluated.
    def emit(name, expr, value):
        if not value.is_finite:
            raise ValueError(name)
        results[name] = dict(expression=expr, reference=str(value),
                             decimal=str(value.evalf(90)))
    a, b = 10**78+31, 10**80+23
    emit("rational-cancellation", f"({a}/{b}+1/{b})*{b}-{a}", (q(a,b)+q(1,b))*b-a)
    emit("rational-power", "(-37/41)^57", q(-37,41)**57)
    emit("rational-sum", f"{a}/{b}+{b}/{a}", q(a,b)+q(b,a))
    for name, expr, exact, independent in [
        ("square-root", "sqrt(2)", s.sqrt(2), lambda: mp.sqrt(2)),
        ("small-residual", "sqrt(10^70+1)-10^35", s.sqrt(10**70+1)-10**35, lambda: mp.sqrt(10**70+1)-10**35),
        ("natural-log", "log(3/2)", s.log(q(3,2)), lambda: mp.log(mp.mpf(3)/2)),
        ("exp", "exp(-3/7)", s.exp(q(-3,7)), lambda: mp.exp(-mp.mpf(3)/7)),
        ("sine", "sin(1/3)", s.sin(q(1,3)), lambda: mp.sin(mp.mpf(1)/3)),
        ("pi", "pi", s.pi, lambda: mp.pi)]:
        emit(name,expr,exact)
        with mp.workdps(200):
            other = independent()
            if abs(mp.mpf(results[name]["decimal"])-other)>abs(other)*mp.mpf("1e-88"):
                raise ValueError(name)
    for name,poly in [("conjugate",x**2-2*x+5),("irrational",3*x**2+2*x+7),("quartic",x**4+1),
                      ("multiple",(x**2+1)**2),("real-and-complex",x**3-1)]:
        roots = s.roots(poly,x)
        if sum(roots.values())!=s.degree(poly,x):
            raise ValueError(name)
        values = []
        for root,k in roots.items():
            if s.simplify(poly.subs(x,root))!=0:
                raise ValueError(name)
            values.append([str(root.as_real_imag()[0].evalf(90)),str(root.as_real_imag()[1].evalf(90)),k])
        results["roots-"+name] = dict(polynomial=str(s.expand(poly)),roots=sorted(values))
    for name,fn,n in [("exp",s.exp(x),34), ("sine",s.sin(3*x),31),
                      ("log",s.log(1+x),25), ("product",s.exp(-x)*s.cos(2*x),23)]:
        series=s.series(fn,x,0,n+1).removeO().expand()
        results["series-"+name]=dict(expression=str(fn),order=n,
            coefficients=[str(series.coeff(x,i)) for i in range(n+1)])
    for name,fn in [("damped",s.exp(-2*t)*s.sin(3*t)),("polynomial",t**4),
                    ("shifted",t**2*s.exp(-t)),("cosine",s.cos(5*t))]:
        transform,abscissa,condition=s.laplace_transform(fn,t,w)
        values=[]
        for point in [q(1,2),s.Integer(2),q(7,3)]:
            expected=transform.subs(w,point)
            integral=s.integrate(fn*s.exp(-point*t),(t,0,s.oo))
            if s.simplify(expected-integral)!=0:
                raise ValueError(name)
            values.append([str(point),str(expected)])
        results["laplace-"+name]=dict(expression=str(fn),transform=str(transform),
            abscissa=str(abscissa),condition=str(condition),samples=values)
    for name,fn,point in [("sinc",s.sin(x)/x,0), ("cosine",(1-s.cos(x))/x**2,0),
                          ("exponential",(s.exp(x)-1-x-x**2/2)/x**3,0),
                          ("removable",(x**3-8)/(x-2),2),
                          ("infinity",(3*x**4-1)/(7*x**4+3*x),s.oo)]:
        value=s.limit(fn,x,point)
        if point!=s.oo and value!=s.limit(fn,x,point,dir="-"):
            raise ValueError(name)
        emit("limit-"+name,f"limit({fn},x,{point})",value)
    return dict(sympy=s.__version__,mpmath=mp.__version__,digits=90,controls=results)


if __name__=="__main__":
    data=run()
    Path("reference.json").write_text(json.dumps(data,indent=2,sort_keys=True)+"\n")
    print(len(data["controls"]), "exact and high-precision controls", data["sympy"], data["mpmath"])

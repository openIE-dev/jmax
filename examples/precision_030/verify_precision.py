"""Reproduce H04 on a JMax 0.1.30 native binary. Python standard library."""
from argparse import ArgumentParser
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
from hashlib import sha256
import json
import math
from pathlib import Path
import subprocess

ROOT=Path(__file__).parent
VERSION="0.1.30"
# Ascending power order. For the repeated quadratic also check the simple
# factor independently when testing isolation of the two distinct roots.
POLYS={"conjugate":[5,-2,1],"irrational":[7,2,3],"quartic":[1,0,0,0,1],
       "multiple":[1,0,2,0,1],"real-and-complex":[-1,0,0,1]}
TRANSFORMS={"damped":([3],[13,4,1]),"cosine":([0,1],[25,0,1]),
            "polynomial":([24],[0,0,0,0,0,1]),"shifted":([2],[1,3,3,1])}
INVALID=["1/0","0^-4","0^0","sqrt(-1)","log(0)","unknown(3)","sin(50)","pi-pi",
         "1e4000","3.1.2","2^5000","(2^4000)^4096","1+2 3","1.2e-",
         "limit(1/x,x,0)","limit(x,x,oo)","limit(1/x^33,x,0)","roots(2,x)",
         "roots(x^13-1,x)","roots(x+y,x)","series(1/x,x,0,2)","series(exp(x),x,1,5)",
         "taylor(sin(x),x,0,65)","laplace(exp(t^2),t,s)","laplace(2,t,t)"]


def check(condition, message):
    if not condition:
        raise ValueError("Precision "+message)


def controls():
    return json.loads((ROOT/"reference.json").read_text())["controls"]


def expression(key,case):
    op=key.split("-")[0]
    if op=="roots":
        return "roots("+case["polynomial"].replace("**","^")+",x)"
    expr=case["expression"].replace("**","^")
    if op=="series":
        return f"taylor({expr},x,0,{case['order']})"
    if op=="laplace":
        return f"laplace({expr},t,w)"
    return expr


def near(s,expected,d):
    check(type(s) is str and len(s)<=d+12,"decimal encoding")
    a,b=D(s),D(expected)
    check(a.is_finite() and b.is_finite(),"finite decimal")
    check(a==0 or len(a.as_tuple().digits)==d,"wrong precision")
    error=abs(a-b)/(abs(b) or D(1))
    check(error<=D(10)**(2-d),"value differs from independent reference")
    return error


def cmul(a,b):
    return a[0]*b[0]-a[1]*b[1],a[0]*b[1]+a[1]*b[0]


def disk(coeffs,center,radius):
    # Expand using binomial coefficients, independently of Rust's Horner shift.
    coefficients=[]
    for j in range(len(coeffs)):
        u,v=Q(1),Q(0)
        a,b=Q(0),Q(0)
        for i in range(j,len(coeffs)):
            k=math.comb(i,j)*coeffs[i]
            a,b=a+k*u,b+k*v
            u,v=cmul((u,v),center)
        coefficients.append((a,b))
    linear=max(map(abs,coefficients[1]))*radius
    remainder=sum((abs(u)+abs(v))*radius**i for i,(u,v) in enumerate(coefficients) if i!=1)
    check(linear>remainder,"root not isolated")


def roots(key,case,r,d):
    name=key[6:]
    coeffs=POLYS[name]
    check(r["kind"]=="roots" and r["variable"]=="x","root mode")
    check(r["center_scale"]=="1"+"0"*(d+32) and r["isolation_radius"]==f"1e-{d+8}","root scale")
    radius=Q(1,10**(d+8))
    unmatched=case["roots"].copy()
    centers=[]
    worst=D(0)
    for z in r["roots"]:
        a,b=D(z["re"]),D(z["im"])
        check(a.is_finite() and b.is_finite() and unmatched,"invalid extra root")
        ref=min(unmatched,key=lambda x:abs(a-D(x[0]))+abs(b-D(x[1])))
        unmatched.remove(ref)
        check(type(z["multiplicity"]) is int and z["multiplicity"]==ref[2],"multiplicity")
        worst=max(worst,near(z["re"],ref[0],d),near(z["im"],ref[1],d))
        check(len(z["center"])==2 and all(isinstance(x,str) and len(x)<d+60 for x in z["center"]),"root center")
        center=tuple(Q(int(x),10**(d+32)) for x in z["center"])
        check(all(abs(c-Q(expected))<radius for c,expected in zip(center,ref[:2])),"center mismatch")
        for other in centers:
            check(max(abs(x-y) for x,y in zip(center,other))>2*radius,"overlapping disks")
        centers.append(center)
        disk([1,0,1] if name=="multiple" else coeffs,center,radius)
        u,v=D(0),D(0)
        norm=D(0)
        for c in reversed(coeffs):
            u,v=cmul((u,v),(a,b))
            u+=c
            norm=norm*(abs(a)+abs(b))+abs(c)
        check((abs(u)+abs(v))/norm<=D(10)**(2-d),"scaled polynomial residual")
    check(not unmatched and sum(z["multiplicity"] for z in r["roots"])==len(coeffs)-1,"root completeness")
    return worst


def validate(data):
    check(data["version"]==VERSION and set(data["runs"])=={"40","80"},"version or run missing")
    cases=controls()
    check(len(cases)==27,"case count")
    errors={}
    with localcontext() as ctx:
        ctx.prec=200
        for digits,run in data["runs"].items():
            d=int(digits)
            check(set(run)==set(cases),"missing control")
            errors[digits]={}
            for key,case in cases.items():
                r=run[key]
                check(r["schema"]=="jmax.precision.v1" and r["input"]==expression(key,case) and r["digits"]==d,"request metadata")
                error=D(0)
                if key.startswith("roots-"):
                    error=roots(key,case,r,d)
                elif key.startswith("laplace-"):
                    a,b=TRANSFORMS[key[8:]]
                    check(r["kind"]=="laplace" and r["variable"]=="w" and r["abscissa"]==case["abscissa"]
                          and r["domain"]=="Re(w) > "+case["abscissa"],"convergence domain")
                    check(r["numerator"]==list(map(str,a)) and r["denominator"]==list(map(str,b)),"transform coefficients")
                    for point,result in case["samples"]:
                        def poly(p):
                            return sum(Q(c)*Q(point)**i for i,c in enumerate(p))
                        check(poly(r["numerator"])/poly(r["denominator"])==Q(result),"transform sample")
                elif key.startswith("series-"):
                    check(r["kind"]=="series" and r["variable"]=="x" and r["center"]=="0"
                          and r["coefficients"]==case["coefficients"],"series coefficient")
                else:
                    if key.startswith(("rational-","limit-")):
                        check(r["kind"]=="rational" and r["exact"]==case["reference"],"reduced fraction")
                    else:
                        check(r["kind"]=="real" and d<r["working_places"]<=1024,"working precision")
                    error=near(r["decimal"],case["decimal"],d)
                errors[digits][key]=format(error,".5E") if error else "0"
    return errors


def main():
    parser=ArgumentParser()
    parser.add_argument("binary",type=Path)
    parser.add_argument("--save",type=Path)
    args=parser.parse_args()
    exe=args.binary.resolve()
    check(subprocess.check_output([exe,"--version"],text=True).strip()=="jmax "+VERSION,"version")
    def call(expr,d,reject=False):
        p=subprocess.run([exe,"eval","--digits",str(d),expr],capture_output=True,timeout=20)
        if reject:
            check(p.returncode==1 and not p.stdout and b"error:" in p.stderr and b"panic" not in p.stderr,expr+" rejection")
            return
        check(p.returncode==0,str(p.stderr[:240]))
        return json.loads(p.stdout)
    data=dict(version=VERSION,binary=sha256(exe.read_bytes()).hexdigest(),runs={})
    for d in (40,80):
        data["runs"][str(d)]={k:call(expression(k,c),d) for k,c in controls().items()}
    data["errors"]=validate(data)
    for expr in INVALID:
        call(expr,40,True)
    for d in [1,201]:
        call("pi",d,True)
    check(call("1/3",40)["exact"]=="1/3","recovery")
    check(subprocess.check_output([exe,"eval","1/3"],text=True).strip()=="I64(0)","legacy syntax")
    if args.save:
        args.save.write_text(json.dumps(data,indent=2)+"\n")
    print("PASS precision 27 controls at 40 and 80 digits, 27 rejections, recovery and legacy division",data["binary"])


if __name__=="__main__":
    main()

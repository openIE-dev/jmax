#!/usr/bin/env python3
"""Compare the public JSON command against Julia LinearAlgebra and mpmath."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import mpmath as mp

mp.mp.dps = 70
exe = Path(sys.argv[1]).resolve()
print("JMax SHA256", hashlib.sha256(exe.read_bytes()).hexdigest())
print("mpmath", mp.__version__, mp.mp.dps, "digits")
cases = []
a = [[2,1+2j,-3j],[1-2j,4,0.5],[3j,0.5,-1]]
tall = [[1,3j,2],[0,4,-1j],[1j,-1,4],[2,3+1j,5j]]
wide = [[1,3j,2,6],[1j,4,-1j,2]]
deficient = [[1,2,1j],[1j,2j,-1],[3,6,2],[2j,4j,0]]
rhs = [[1,2j],[2j,-1],[4,0.5],[2+1j,3]]
for scale in (1.0,1e180,1e-180):
    def sc(mat):
        return [[v*scale for v in row] for row in mat]
    cases.append(("eigh",sc(a),None,0))
    for m in (tall,wide):
        cases.append(("qr",sc(m),None,0))
    for m in (tall,wide,deficient):
        cases.append(("lstsq",sc(m),sc(rhs[:len(m)]),1e-12))
cases.extend([("eigh",[[2,0],[0,2]],None,0),("eigh",[[0]],None,0),
              ("lstsq",[[0,0],[0,0]],rhs[:2],1e-12),
              ("lstsq",[[1,0],[0,1e-7]],rhs[:2],1e-6),
              ("lstsq",[[1,0],[0,1e-7]],rhs[:2],1e-8),
              ("lstsq",[[1,1j]],[[2,0]],1e-12)])

# Generate Julia literals from this fixed numeric corpus only.
def literal(mat):
    def z(x):
        return f"complex({float(x.real)!r},{float(x.imag)!r})"
    return ("reshape(ComplexF64[" + ",".join(z(x) for col in zip(*mat) for x in col)
            + f"],{len(mat)},{len(mat[0])})")

program = ['using LinearAlgebra', 'println("Julia ",VERSION)',
           'emit(xs)=println(join(xs," "))']
for op,mat,b,tol in cases:
    program.append("A="+literal(mat))
    if op=="eigh":
        program.append("emit(eigvals(Hermitian(A)))")
    elif op=="qr":
        program.append("F=qr(A,ColumnNorm());emit(vcat(F.p .- 1,abs.(diag(F.R))))")
    else:
        program.append(f"X=pinv(A;rtol={tol})*{literal(b)};emit(vcat(rank(A;rtol={tol}),svdvals(A),vec(real.(X)),vec(imag.(X))))")
lines = subprocess.check_output([os.environ.get("JULIA","julia"),"--startup-file=no","-"],
                                input="\n".join(program),text=True,timeout=120).splitlines()
print(lines.pop(0))
assert len(lines)==len(cases)
worst = 0
def check(actual,expected,scale=None):
    global worst
    if scale is None:
        scale = mp.norm(expected)
    err = mp.norm(actual-expected)/(scale or 1)
    worst = max(worst,float(err))
    if not err <= mp.mpf("1e-10"):
        raise AssertionError((case,op,float(err),actual,expected))

def cells(a):
    return [[[x.real,x.imag] for x in row] for row in a]

def decode(a):
    return mp.matrix([[mp.mpc(*x) for x in row] for row in a])

with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp)/"input.json"
    for case,((op,mat,b,tol),line) in enumerate(zip(cases,lines)):
        req = dict(op=op,a=cells(mat))
        if b is not None:
            req.update(b=cells(b),rcond=tol)
        path.write_text(json.dumps(req,allow_nan=False))
        out=json.loads(subprocess.check_output([exe,"linalg",path],timeout=10))
        assert out["schema"]=="jmax.linalg.v1" and out["op"]==op
        jl=list(map(float,line.split()))
        A=mp.matrix(mat)
        m,n=A.rows,A.cols
        k=min(m,n)
        if op=="eigh":
            d=mp.matrix(out["values"])
            v=decode(out["vectors"])
            check(d,mp.eighe(A,eigvals_only=True))
            check(d,mp.matrix(jl))
            check(A*v,v*mp.diag(d),mp.norm(A))
            check(v.H*v,mp.eye(n))
        elif op=="qr":
            q,r=decode(out["q"]),decode(out["r"])
            p=out["permutation"]
            assert sorted(p)==list(range(n)) and p==jl[:n]
            check(q.H*q,mp.eye(k))
            check(q*r,mp.matrix([[row[i] for i in p] for row in mat]))
            # Recompute each greedy pivot in extended precision.
            cols=[A[:,i] for i in range(n)]
            diag=[]
            for i in p[:k]:
                assert i==max(range(n),key=lambda j:mp.norm(cols[j]))
                diag.append(mp.norm(cols[i]))
                v=cols[i]/diag[-1]
                cols=[x-v*mp.fdot(x,v,conjugate=True) for x in cols]
            got=mp.matrix([abs(r[i,i]) for i in range(k)])
            check(got,mp.matrix(jl[n:]))
            check(got,mp.matrix(diag))
            assert all(r[i,j]==0 for i in range(k) for j in range(i))
        else:
            B=mp.matrix(b)
            u,s,vh=mp.svd(A)
            inv=[1/sj if sj>tol*s[0] else 0 for sj in s]
            assert out["rank"]==jl[0]==sum(x!=0 for x in inv)
            check(mp.matrix(out["singular_values"]),s)
            check(mp.matrix(out["singular_values"]),mp.matrix(jl[1:k+1]))
            check(out["cutoff"],tol*s[0])
            x=decode(out["x"])
            check(x,vh.H*mp.diag(inv)*u.H*B)
            ref=mp.matrix(n,B.cols)
            for i in range(n*B.cols):
                ref[i%n,i//n]=mp.mpc(jl[k+1+i],jl[k+1+n*B.cols+i])
            check(x,ref)
            for j in range(B.cols):
                check(out["residual_norms"][j],mp.norm((A*x-B)[:,j]),mp.norm(B[:,j]))
        print("PASS",case+1,op,f"{m}x{n}")
print(f"PASS {len(cases)} complex matrices across Julia and mpmath, largest normalized error {worst:.3g} <= 1e-10")

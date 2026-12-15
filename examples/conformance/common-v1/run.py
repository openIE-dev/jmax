"""Run fixed programs. No code is interpolated from evidence files."""
import json, subprocess
from pathlib import Path
from recipes import recipes

scopes = ("Octave", "R", "Julia")
preambles = ("""
disp(version)
a=diag([4,9]); v=[3,1,2]; i=1:3; d=[10,5,10]; z=3+4i; g=(50-50)/(50+50);
m=reshape(1:4,2,2); h=[1,2;3,4]; w=[9,4,8]; x=3; u=5;
choose=@(n) 3*(n<2)+9*(n>=2); assert(3>2); checked=4; sq=@(x) x*x;
total=0; for j=1:4, total+=j; end
""", """
cat(R.version.string, "\\n", sep="")
a=diag(c(4,9)); v=c(3,1,2); i=1:3; d=c(10,5,10); z=3+4i; g=(50-50)/(50+50)
m=matrix(1:4,2,2); h=matrix(c(1,3,2,4),2,2); w=c(9,4,8); x=3; u=5
choose=function(n) if(n<2) 3 else 9
stopifnot(3>2); checked=4; sq=function(x) x*x
total=0; for(j in 1:4) total=total+j
sv=svd(a); aa=c(1,0,0); bb=c(0,1,0)
""", """
using LinearAlgebra, Statistics, SparseArrays
println(VERSION)
a=Matrix(Diagonal([4.,9.])); v=[3,1,2]; i=collect(1:3); d=[10.,5.,10.]; z=3+4im; g=(50-50)/(50+50)
m=reshape(1:4,2,2); h=[1 2;3 4]; w=[9,4,8]; x=3; u=5
choose(n)=n<2 ? 3 : 9
@assert 3>2
checked=4; sq(x)=x*x
total=0; for j in 1:4; global total+=j; end
""")
outputs = (r"""printf('%s\t%d %d',name,rows(y),columns(y)); printf(' %.17g',y(:)); printf('\n');""",
           r"""cat(name,"\t",NROW(y)," ",NCOL(y)," ",paste(sprintf("%.17g",as.numeric(y)),collapse=" "),"\n",sep="")""",
           r"""println(name,"\t",size(y,1)," ",size(y,2)," ",join(Float64.(y isa Number ? [y] : vec(y))," "))""")

def source(n):
    return preambles[n] + "".join(f'name="{key}"; y={expr[n]}; {outputs[n]}\n'
                                   for key,expr in sorted(recipes.items()))

def run():
    results={}
    for n,command in enumerate((["octave-cli","-qf","--no-history"],["Rscript","--vanilla","-"],
                                 ["julia","--startup-file=no","-"])):
        program=source(n)
        stdout=subprocess.run(command,input=program,text=True,stdout=subprocess.PIPE,
                              check=True,timeout=120).stdout
        results[scopes[n]]={"source":program,"stdout":stdout}
    print(json.dumps(results,indent=2))

if __name__=="__main__":
    run()

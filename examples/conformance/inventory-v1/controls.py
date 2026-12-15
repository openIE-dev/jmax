"""Independent small numerical cases. Names with no control remain unverified."""
import json,math as m
from pathlib import Path
tests={}
def add(name,args,want):
    assert name not in tests
    tests[name]={"input":f"{name}({args})","expected":want}
for name in "sin cos tan asin acos exp log log2 log10 sqrt floor ceil round abs".split():
    add(name,"0.4",getattr(m,name,{"abs":abs,"round":round}.get(name))(.4))
for name,answer in dict(ln=m.log(2),factorial=2,gamma=1,lgamma=0,ln_gamma=0,erf=m.erf(2),erfc=m.erfc(2)).items():
    add(name,"2",answer)
add("pow","2,3",8)
add("atan2","1,0",m.pi/2)
add("clamp","8,1,4",4)
add("normal_pdf","0.0",1/m.sqrt(2*m.pi))
add("normal_cdf","0.0",.5)
a="[[4.0,0.0],[0.0,9.0]]"
u=[[4,0],[0,9]]
i=[[1,0],[0,1]]
v=[[1/4,0],[0,1/9]]
for name,w in dict(det=36,trace=13,tr=13,transpose=u,inv=v,inverse=v,pinv=v,
                   rank=2,svd=[9,4],cholesky=[[2,0],[0,3]],chol=[[2,0],[0,3]],cond=2.25).items():
    add(name,a,w)
for name in ["eye","identity"]:add(name,"2",i)
add("solve",a+",[8.0,27.0]",[2,3])
add("matmul",a+","+a,[[16,0],[0,81]])
add("dot","[1,2],[2,3]",8)
add("cross","[1,0,0],[0,1,0]",[0,0,1])
add("norm","[3,4]",5)
add("zeros","2,2",[[0,0],[0,0]])
add("ones","2,2",[[1,1],[1,1]])
add("linspace","0,2,3",[0,1,2])
add("polyval","[1,2,1],2",9)
s="sparse([0,1],[0,1],[2.0,4.0],2,2)"
add("spmv",s+",[3.0,5.0]",[6,20])
add("spsolve",s+',[6.0,20.0],"lu"',[3,5])
for name,w in dict(sum=6,prod=6,min=1,max=3,mean=2,std=1,var=1,variance=1,median=2,
                   sort=[1,2,3],cumsum=[3,4,6],diff=[-2,1],len=3,size=3,copy=[3,1,2]).items():
    add(name,"[3.0,1.0,2.0]",w)
add("unique","[1,1,2]",[1,2])
add("percentile","[1,2,3],0.5",2)
for name in ["correlation","corr","pearson","covariance","cov"]:
    add(name,"[1.0,2.0,3.0],[1.0,2.0,3.0]",1)
add("fft","[1.0,0.0,0.0,0.0]",[1,1,1,1])
add("convolve","[1,2,3],[1,-1]",[1,1,1,-3])
add("fir_filter","[1.0,2.0,3.0],[1.0,0.0]",[1,2,3])
for name,w in dict(hann=[0,1,0],hamming=[0.08,1,0.08],blackman=[0,1,0]).items():add(name,"3",w)
add("smith_gamma","[50.0,0.0,50.0]",[0,0])
add("smith_sphere","[0.0,0.0]",[0,0,1])
for name,w in dict(real=3,imag=4,phase=m.atan2(4,3)).items():add(name,"complex(3.0,4.0)",w)
x="reshape([1,2,3,4],[2,2])"
add("shape",x,[2,2])
add("ndims",x,2)
add("flatten",x,[1,2,3,4])
add("to_matrix",x,[[1,3],[2,4]])
add("mask","[1,2,3],[1,0,1]",[1,3])
for name,w in dict(sigmoid=.5,tanh_act=0,gelu=0,swish=0,relu=0).items():add(name,"0.0",w)
add("softmax","[0.0,0.0]",[.5,.5])
add("mse_loss","[1.0,2.0],[0.0,1.0]",1)
add("accuracy","[1,0],[1,0]",1)
add("sma","[1.0,2.0,3.0],2",[1.5,2.5])
add("npv","0.0,[1.0,2.0,3.0]",6)
add("max_drawdown","[10.0,5.0,10.0]",.5)
for name,source,answer in [
    ("let","let x = 3\nx + 4",7),
    ("fn","fn sq(x: float) -> float:\n  x*x\nsq(3.0)",9),
    ("assert",'assert 3 > 2, "relation"\n4',4),
    ("for","let mut total = 0\nfor i in 1..5:\n  total += i\ntotal",10),
    ("comprehension","[i*i for i in 1..4]",[1,4,9]),
    ("index","[9,4,8][0]",9),
    ("slice","[9,4,8][1:]",[4,8]),
    ("transpose operator","[[1,2],[3,4]]'",[[1,3],[2,4]]),
    ("matrix multiply","[[1,2],[3,4]] * [[1,0],[0,1]]",[[1,2],[3,4]]),
    ("power","2^3",8),("power alias","2**3",8),
    ("conditional","fn choose(n: i64) -> i64:\n  if n < 2:\n    return 3\n  else:\n    return 9\nchoose(1)",3),
    ("reduction","sum([i*i for i in 1..4])",14),
    ("compound","let mut x = 5\nx += 4\nx",9),
    ("plot value","let x = [1,2,3]\nplot line x\nsum(x)",6)
]:
    tests["syntax/"+name]=dict(input=source,expected=answer)
tests["normal_cdf"]["atol"]=1e-9
tests["spsolve"]["input"]+=".x"
tests["mask"]["input"]="flatten("+tests["mask"]["input"]+")"
if __name__=="__main__":
    Path("result/controls.json").write_text(json.dumps(tests,indent=2,sort_keys=True)+"\n")

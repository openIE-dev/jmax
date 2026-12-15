from pathlib import Path
import subprocess,hashlib,json
program=Path("jmax").resolve()
commands=["sqrt(2)","sqrt(10^70+1)-10^35","(-37/41)^57","sin(1/3)","limit(sin(x)/x,x,0)","taylor(exp(x),x,0,6)","laplace(exp(-2*t)*sin(3*t),t,w)","solve(x^2-2*x+5,x)"]
for expr in commands:
 p=subprocess.run([program,"eval",expr],capture_output=True,text=True,timeout=8)
 print(expr,p.returncode,(p.stdout+p.stderr).strip()[:240])
for expr in ["1/3","-37/41","1.0/3.0","sin(1.0/3.0)","(-37.0/41.0)^57","1/(sqrt(10.0^70+1)+10.0^35)"]:
 p=subprocess.run([program,"eval",expr],capture_output=True,text=True,timeout=8)
 print(expr,p.returncode,(p.stdout+p.stderr).strip()[:240])

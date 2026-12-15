"""Record 0.1.30 behavior on selected conditional-integration requests."""
from pathlib import Path
import hashlib
import subprocess

exe = Path("jmax").resolve()
print("sha256", hashlib.sha256(exe.read_bytes()).hexdigest())
for expr in ["integrate(exp(a*x),x)", "integrate(exp(a*x),x,0,oo)",
             "integrate(exp(a*abs(t-b)),t,-oo,oo)", "refine_real(abs(t-2),t)",
             "reduce_real(a,a,lt)", "laplace(exp(-2*t),t,s)"]:
    for flags in ([], ["--digits", "40"]):
        p = subprocess.run([exe, "eval", *flags, expr], capture_output=True,
                           text=True, timeout=8)
        print(" ".join(["eval", *flags, expr]), "exit", p.returncode,
              " ".join((p.stdout + p.stderr).split())[:490])

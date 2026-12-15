"""Read-only baseline for the H03 controls."""
from pathlib import Path
import hashlib
import subprocess

exe = Path("jmax").resolve()
print("sha256", hashlib.sha256(exe.read_bytes()).hexdigest())
for expression in (
    "simplify((x^2-1)/(x-1))", "simplify(x/x)", "simplify(sqrt(x^2))",
    "solve((x^2-1)/(x-1),x)", "solve(x/x-1,x)", "solve(x^2-1>=0,x)",
    "simplify((x^2-1)/(x-1),x)", "reduce((x-3)/(x+2),x,ge)",
    "system(a*x+y-1,x+a*y-1,x,y,a)",
):
    for flags in ([], ["--digits", "40"]):
        p = subprocess.run([exe, "eval", *flags, expression], capture_output=True,
                           text=True, timeout=8)
        print(" ".join(["eval", *flags, expression]), "exit", p.returncode,
              " ".join((p.stdout + p.stderr).split())[:240])

"""Compare a trusted local JMax notebook with a separate DFT and outcome tree."""
import cmath
from fractions import Fraction as F
import hashlib
import itertools
import json
import math
from pathlib import Path
import subprocess
import sys

def design(n):
    # Enumerate all potential attempt outcomes. Bits beyond the first
    # receipt have no effect on cost. Blocked windows use every attempt.
    delivery, attempts = F(0), F(n, 20)
    for case in itertools.product([0, 1], repeat=n):
        weight = F(19, 20) * F(4, 5)**sum(case) * F(1, 5)**case.count(0)
        if 1 in case:
            delivery += weight
            attempts += weight * (1 + case.index(1))
        else:
            attempts += weight * n
    energy = F(1, 25) + attempts / 10
    return delivery, attempts, energy, energy / delivery

def reference():
    samples = [0.4 * math.sin(math.tau*17*i/256) +
               0.2 * math.cos(math.tau*41*i/256) for i in range(256)]
    def amplitude(k):
        return abs(sum(x*cmath.exp(-1j*math.tau*k*i/256)
                       for i,x in enumerate(samples))) / 128
    one, three = design(1), design(3)
    return [amplitude(17), amplitude(41), 1000*F(1, 10)/50,
            one[0], three[0], three[1], one[2], three[2], one[3], three[3], 1536/three[3]]

def check(actual):
    expected = list(map(float, reference()))
    if not isinstance(actual, list) or len(actual) != len(expected):
        raise ValueError("Expected eleven numeric values")
    for pos, (v, ref) in enumerate(zip(actual, expected), 1):
        if type(v) not in (float, int) or not math.isclose(v, ref, rel_tol=1e-9, abs_tol=1e-10):
            raise ValueError(f"Position {pos} returned {v}, expected {ref}")
    return expected

if __name__ == "__main__":
    exe, notebook = [Path(p).resolve() for p in sys.argv[1:]]
    output = subprocess.check_output([exe, "notebook", notebook, "--fresh", "--json"],
                                     timeout=30)
    actual = json.loads(output)["result"]["numeric"]
    expected = check(actual)
    digest = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
    print(json.dumps(dict(engine=digest(exe), notebook=digest(notebook),
                          observed=actual, reference=expected), indent=2, allow_nan=False))

"""One expression and independent numerical control for each interactive edit."""
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = json.loads((HERE / "budget.json").read_text())


def fingerprint(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def order(round_id, task):
    # Rotate the adjacent JMax pair around the references and reverse on odd rounds.
    roles = SPEC["roles"].copy()
    if round_id % 2:
        roles[:2] = reversed(roles[:2])
    i = (round_id + list(SPEC["workloads"]).index(task)) % 4
    return roles[2:2+i] + roles[:2] + roles[2+i:]


def source(role, task, edit):
    n = SPEC["workloads"][task]
    jmax = role in ("candidate", "baseline")
    k = "k" if jmax else f"(1:{n})"
    mul = " .* " if role in ("julia", "octave") else " * "
    power = ".^" if role in ("julia", "octave") else "^"
    sin = "sin." if role == "julia" else "sin"
    sub = " .- " if role == "julia" else " - "
    # Each request changes the physical input, including the first request in a block.
    if task == "harvest":
        term = f"{(9000+edit)/1000:.3f}*{sin}({k}*{math.pi/n:.17f})"
        scale = "/60.0"
    elif task == "projection":
        w = 2 * math.pi * (23+edit) / n
        add = " .+ " if role == "julia" else " + "
        term = f"{sin}({k}*{w:.17f}){mul}{sin}({k}*{w:.17f}{add}0.25)"
        scale = f"*2.0/{n}.0"
    elif task == "delivery":
        # At least one of three independent attempts reaches each site.
        term = f"(1.0{sub}({k}*{(8000+edit)/1e8:.8f}){power}3)"
        scale = f"/{n}.0"
    elif task == "variance":
        term = f"(({k}*{(1000+edit)/1000:.3f}){sub}{(n+1)*(1000+edit)/2000:.4f}){power}2"
        scale = f"/{n-1}.0"
    else:
        raise ValueError(task)
    expr = f"sum({term}" + (f" for k in 1..={n}" if jmax else "") + ")" + scale
    if jmax:
        expr = json.dumps({"op":"replace","source":expr}, separators=(",",":"))
    return (expr + "\n").encode()


@lru_cache(maxsize=None)
def expected(task, edit):
    n = SPEC["workloads"][task]
    if task == "harvest":
        return (9000+edit) / (60000 * math.tan(math.pi/(2*n)))
    if task == "projection":
        # Orthogonal integer-frequency bins, excluding DC and Nyquist.
        return math.cos(0.25)
    if task == "delivery":
        return 1 - ((8000+edit)/1e8)**3 * n * (n+1)**2 / 4
    if task == "variance":
        return ((1000+edit)/1000)**2 * n * (n+1) / 12
    raise ValueError(task)


def edits(round_id):
    width = 1 + SPEC["warmups"] + SPEC["requests"]
    return range(round_id * width, (round_id+1)*width)


def digest_inputs(role, task, round_id):
    return hashlib.sha256(b"".join(source(role, task, i) for i in edits(round_id))).hexdigest()

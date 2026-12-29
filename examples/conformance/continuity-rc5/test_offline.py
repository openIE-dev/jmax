"""Linux x86-64 with the pinned local Docker image. No network required."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile

runner, exe, pkg, archive = map(Path, sys.argv[1:])


def run(mode, data, *flags, reject=None):
    p = subprocess.run([sys.executable, "-IB", runner, mode, "--engine", exe, *flags],
                       input=data, capture_output=True, timeout=50)
    if reject:
        if p.returncode == 0 or p.stdout or reject not in p.stderr:
            raise ValueError((mode, reject, p.returncode, len(p.stdout), p.stderr[:120]))
    elif p.returncode:
        raise ValueError((mode, p.returncode, p.stderr[:160]))
    return p.stdout


def request(i, name, args):
    return (json.dumps(dict(jsonrpc="2.0", id=i, method="tools/call",
                            params=dict(name=name, arguments=args)))+"\n").encode()


def expect(ok, label):
    if not ok:
        raise ValueError(label)
    print("PASS", label, flush=True)


with tempfile.TemporaryDirectory() as path:
    bad = Path(path)/"changed.zip"
    bad.write_bytes(archive.read_bytes()+b"!")
    run("projects", b"", "--archive", bad, "--companion", pkg, reject=b"Unexpected file digest")
    print("PASS reject modified projects", flush=True)
out = run("projects", b"", "--archive", archive, "--companion", pkg)
expect(out.splitlines() == [b"PASS packages", b"PASS composition"], "offline projects")
run("run", b"x" * (1024*1024 + 1), reject=b"Input limit exceeded")
run("mcp", b"{}\n"*129, reject=b"Request limit exceeded")
print("PASS input and batch limits", flush=True)
for expr in [b"("*33+b"1"+b")"*33, b"matmul(ones(150,150),ones(150,150))", b"hamming(1000001)"]:
    run("run", expr, reject=b"Calculation rejected")
print("PASS nesting, compute and array limits", flush=True)
calls = b"".join(request(i, "eval", dict(expr="hann(16000)")) for i in range(6))
expect(900000 < len(run("mcp", calls)) < 1048576, "below aggregate output limit")
run("mcp", calls + request(6, "eval", dict(expr="hann(16000)")), reject=b"Output limit exceeded")
print("PASS aggregate output limit", flush=True)
calls = [request(0, "stats", dict(file="data.csv")),
         request(1, "eval", dict(expr="api_key=DEMO_MARKER")),
         request(2, "eval", dict(expr="6*7"))]
out = run("mcp", b"".join(calls))
rows = [json.loads(row)["result"] for row in out.splitlines()]
expect([r["isError"] for r in rows] == [True, True, False] and b"DEMO_MARKER" not in out
       and "42" in rows[2]["content"][0]["text"], "eval only, redaction and recovery")
expect(run("run", b"6*7\n").strip() == b"42", "CLI recovery")

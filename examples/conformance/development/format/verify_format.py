"""Replay the Studio inputs against a JMax 0.1.33 executable. Requires Python 3.10+."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parent
binary = Path(sys.argv[1]).resolve()
if not __debug__:
    raise RuntimeError("Run the verifier with assertions enabled")


def run(*args, data=b"", status=0):
    result = subprocess.run([binary, *args], input=data, capture_output=True, timeout=40)
    assert result.returncode == status, (args, result.returncode, result.stderr)
    if status:
        assert result.stderr and not result.stdout
    return result.stdout if not status else result.stderr


def read(name):
    return (root / name).read_bytes()


def sha(data):
    return hashlib.sha256(data).hexdigest()


assert run("--version").strip() == b"jmax 0.1.33"
corpus = json.loads(read("corpus.json"))
assert len(corpus) == 56
logs = read("kernel.log").decode().splitlines()
anchors = edits = 0
for path, source in corpus.items():
    raw = source.encode()
    result = json.loads(run("fmt", "--json", data=raw))
    text = result["source"].encode()
    n = len(result["anchors"])
    k = len(result["edits"])
    assert f"MODULE {path} {sha(raw)} {sha(text)} {n} {k}" in logs, path
    replay = source.encode("utf-16-le")
    for edit in reversed(result["edits"]):
        i, j = edit["from"] * 2, edit["to"] * 2
        assert not replay[i:j].decode("utf-16-le").strip(" \t")
        assert not edit["insert"].strip(" ")
        replay = replay[:i] + edit["insert"].encode("utf-16-le") + replay[j:]
    assert replay.decode("utf-16-le").encode() == text
    assert run("fmt", "--check", "-", data=text) == b""
    anchors += n
    edits += k
assert (anchors, edits) == (5595, 986)
with tempfile.TemporaryDirectory() as tmp:
    p = Path(tmp) / "input.jm"
    sample = read("calibration.jm").replace(b"\r\n", b"\n")
    expected = read("expected.jm").replace(b"\r\n", b"\n")
    p.write_bytes(sample)
    assert b"needs formatting" in run("fmt", p, "--check", status=1)
    assert run("fmt", p) == expected
    assert p.read_bytes() == sample
    assert run("fmt", data=sample.replace(b"\n", b"\r\n")) == expected.replace(b"\n", b"\r\n")
    for program, value in [(sample, [10, 6, 4]), (read("recover.jm"), [2, 4, 2]),
                           (b"let A=[1,2;3,4]\nA*A", [[7, 10], [15, 22]])]:
        for code in (program, run("fmt", data=program)):
            p.write_bytes(code)
            assert json.loads(run("run", p)) == value
    p.write_bytes(read("diagnostics.jm"))
    old = run("run", p, status=1)
    result = json.loads(run("fmt", "--json", p))
    p.write_bytes(result["source"].encode())
    new = run("run", p, status=1)
    for line, a, b in [(2, 5, 3), (6, 13, 10), (8, 1, 1)]:
        assert f"at {line}:{a}".encode() in old and f"at {line}:{b}".encode() in new
        assert {"original": {"line": line, "col": a}, "formatted": {"line": line, "col": b}} in result["anchors"]
    for broken in (read("invalid.jm"), b"let x=\"open", b"[1;2,3]", b"[1,2;3]", b"[1;;3]"):
        p.write_bytes(broken)
        run("fmt", p, status=2)
        assert p.read_bytes() == broken
    assert run("fmt", data=sample) == expected
print("PASS format 56 modules, 5595 anchors, 986 edits, CLI status, numeric replay and diagnostic remap", sha(binary.read_bytes()))

"""Check local sensor boundaries and heap configuration on the released binary."""
import hashlib, json, os, subprocess, sys
from pathlib import Path

exe = Path(sys.argv[1]).resolve()
if not __debug__ or subprocess.check_output([exe, "--version"]).strip() != b"jmax 0.1.34-rc.13":
    raise ValueError("expected rc.13 and assertions")
def invoke(*args, **env):
    return subprocess.run([exe, *args], input=b"", capture_output=True, timeout=10,
                          env={**os.environ, **env})

def denied(p, reason=b""):
    assert p.returncode == 2 and not p.stdout and reason in p.stderr, (p.returncode, p.stderr[:160])

for value in ["", "0", "-1", "nan", "1073741825", "18446744073709551616"]:
    denied(invoke("eval","6*7", JMAX_HEAP_BYTES=value), b"invalid heap limit")
    denied(invoke("--isolate","--heap-bytes",value,"--","eval","6*7"))
for value in ["0","1","31","18446744073709551615"]:
    denied(invoke("energy","--device-seconds",value), b"2 through 30")
denied(invoke("energy","--device-seconds","2","--max-n","16"))
denied(invoke("energy","--device-seconds","2", JMAX_TOOL_CHILD="1"), b"requires local access")
if sys.platform != "darwin":
    denied(invoke("energy","--device-seconds","2"), b"sensor unavailable")
p = invoke("--isolate","--heap-bytes","16777216","--","eval","6*7")
assert p.returncode == 0 and p.stdout.strip()==b"I64(42)" and not p.stderr
print(json.dumps(dict(binary=hashlib.sha256(exe.read_bytes()).hexdigest(), invalid_heap=12,
                      invalid_windows=4, conflicting_flags=True, child_denied=True,
                      unsupported_refusal=sys.platform!="darwin", recovery=42)))

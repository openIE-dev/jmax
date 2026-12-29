"""Verify signed replay records. Pin the expected public key outside this directory."""
from pathlib import Path
import sys, hashlib, json, subprocess, tempfile

base = Path(__file__).resolve().parent
manifest = (base/"manifest.json").read_bytes()
def verify(body):
    return subprocess.run(["ssh-keygen","-Y","verify","-f",base/"allowed_signers","-I","jmax-build",
                           "-n","jmax-build","-s",base/"manifest.json.sig"],input=body,capture_output=True)
result = verify(manifest)
if result.returncode or not verify(manifest+b" ").returncode:
    raise ValueError("Signature or negative control failed")
print(result.stdout.decode().strip())
def files(root, expected):
    for name, digest in expected.items():
        path = (root/name).resolve()
        if not path.is_relative_to(root) or hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
            raise ValueError(name)
    print(len(expected),"file checks passed")
data = json.loads(manifest)
files(base,data["replays"])
if len(sys.argv)>1:
    files(Path(sys.argv[1]).resolve(),data["materials"])
if len(sys.argv)>2:
    files(Path(sys.argv[2]).resolve(),data["assets"])

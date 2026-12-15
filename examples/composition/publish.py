"""Publish an isolated sample catalog with a disposable demonstration key."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

def publish(tool, output):
    output.mkdir()
    sources = Path(__file__).resolve().parent / "sources"
    with tempfile.TemporaryDirectory() as temp:
        private = Path(temp) / "seed"
        pub = output / "public.hex"
        subprocess.run([tool, "keygen", private, pub], check=True)
        key = pub.read_text()
        names = {}
        for package in sorted(sources.iterdir()):
            if not package.is_dir():
                continue
            name = json.loads((package/"JMax.json").read_text())["name"]
            names[name] = [key]
            subprocess.run([tool, "publish", package, private, output/"registry"], check=True)
        policy = dict(schema=1, publishers=names, revoked_packages=[], revoked_keys=[])
        (output/"trust.json").write_text(json.dumps(policy, indent=2)+"\n")

if __name__ == "__main__":
    publish(Path(sys.argv[1]).resolve(), Path(sys.argv[2]))

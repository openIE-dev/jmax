"""Run a trusted qualification command against a private snapshot of the approved executable.

Use the signed report to verify this driver first. Example from the repository root:
python3 -B examples/conformance/release-rc13/frozen.py /path/to/jmax -- python3 -B examples/conformance/release-rc13/dispatch.py '{jmax}'
"""
from pathlib import Path
import hashlib
import os
import platform
import subprocess
import sys
import tempfile

APPROVED = {
    ("Linux", "x86_64"): "2fd74b344a97551d390bc8cb91be4426a6fe3a2199fad337260f0726521f6faf",
    ("Darwin", "arm64"): "26c451e58ba06f53170b63f3112116cec733b535d58b4d767f1965d0e15c02b5",
}


def qualify(binary, command):
    expected = APPROVED.get((platform.system(), platform.machine()))
    if not expected or "{jmax}" not in command:
        raise ValueError("Use a supported host and a {jmax} argument")
    with tempfile.TemporaryDirectory(prefix="jmax-rc13-") as tmp:
        exe = Path(tmp).resolve() / "jmax"
        with Path(binary).open("rb") as src:
            data = src.read(32 * 1024 * 1024)
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError("Expected the published rc.13 executable")
        exe.write_bytes(data)
        exe.chmod(0o500)
        args = [str(exe) if arg == "{jmax}" else arg for arg in command]
        env = dict(os.environ, PATH=str(exe.parent) + os.pathsep + os.environ.get("PATH", ""))
        result = subprocess.run(args, env=env)
        if hashlib.sha256(exe.read_bytes()).hexdigest() != expected:
            raise ValueError("Executable changed during qualification")
        return result.returncode


if __name__ == "__main__":
    if len(sys.argv) < 4 or sys.argv[2] != "--":
        raise SystemExit("Usage: frozen.py BINARY -- COMMAND ... {jmax} ...")
    try:
        sys.exit(qualify(sys.argv[1], sys.argv[3:]))
    except ValueError as e:
        raise SystemExit(str(e))

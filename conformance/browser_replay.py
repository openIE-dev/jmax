"""Verify the narrow browser and clean CPU replay without promoting whole criteria."""
import subprocess

ID = "browser-rc5"
PIN = "57c77a0b82116767f76869a652db600d7ffc70d8aab8b9ed1e4fdf11f9e82873"


def check(base, digest):
    path = base / "evidence" / ID
    sums = path / "SHA256SUMS"
    if digest(sums) != PIN:
        raise ValueError("Browser replay manifest")
    key = path.parent / "notebook-rc2/allowed_signers"
    result = subprocess.run(["ssh-keygen", "-Y", "verify", "-f", key, "-I", "jmax-build",
                             "-n", "jmax-build", "-s", str(sums)+".sig"],
                            input=sums.read_bytes(), capture_output=True, timeout=10)
    if result.returncode:
        raise ValueError("Browser replay signature")
    for line in sums.read_text().splitlines():
        expected, name = line.split()
        if digest(path / name) != expected:
            raise ValueError("Browser replay " + name)
        if name in ("replay.sh", "inputs.sha256"):
            if digest(base.parent/"examples"/"conformance"/ID/name) != expected:
                raise ValueError("Browser replay source " + name)

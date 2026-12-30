"""Require both release targets, both builders and both independent downloads."""
import subprocess

ID = "delivery-rc5"
PIN = "3bcc9e9574fc2b072adfc5b4894514315c1c0c7be13d6d0187fcd689be8f6f82"


def check(base, load, digest):
    def require(ok, reason):
        if not ok:
            raise ValueError("Delivery replay " + reason)
    path = base / "evidence" / ID
    manifest = path / "manifest.json"
    require(digest(manifest) == PIN, "manifest")
    data = load(manifest)
    for name, expected in data["files"].items():
        require(digest(path/name) == expected, name)
    for folder, files in data["sources"].items():
        for name, expected in files.items():
            require(digest(base.parent/"examples/conformance"/folder/name) == expected, name)
    for file in (manifest, path/"SHA256SUMS"):
        proc = subprocess.run(["ssh-keygen","-Y","verify","-f",path.parent/"notebook-rc2/allowed_signers",
                               "-I","jmax-build","-n","jmax-build","-s",str(file)+".sig"],
                              input=file.read_bytes(), capture_output=True, timeout=10)
        require(proc.returncode == 0, "signature")
    expected = {name:sha for sha,name in (line.split() for line in (path/"SHA256SUMS").read_text().splitlines())}
    require(len(expected)==2, "artifact count")
    for tag, target in (("f","x86_64-unknown-linux-gnu"),("m","aarch64-apple-darwin")):
        build = (path/f"delivery37{tag}.log").read_text().splitlines()
        download = (path/f"download-{tag}.log").read_text().splitlines()
        require({name:sha for sha,name in (line.split() for line in build[:2])} == expected, "build")
        name = f"jmax-recovery-0.1.34-rc.5-{target}.tar"
        require(download[1].split() == [expected[name],name] and download[2:4] ==
                ["Verified 0.1.34-rc.5","Verified 0.1.33"], "download")
        require(build[-1] == download[-1] and build[-1].startswith("PASS "+target+" ") and
                "99 commands, 92 schemas, 8372 denials" in build[-1], "native")
    return data["tested"]

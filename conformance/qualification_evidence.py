"""Verify the offline kit records without granting full workflow credit."""
import subprocess

ID = "qualification-rc5"
PIN = "ab7d9a67e37a6576098f43f4dd9b33bb563d8518f661aed0d5f83590c0881adc"


def check(base, load, digest):
    def require(value, label):
        if not value:
            raise ValueError("Study kit evidence " + label)

    folder = base / "evidence" / ID
    manifest = folder / "manifest.json"
    require(digest(manifest) == PIN, "manifest")
    key = folder / "allowed_signers"
    require(digest(key) == digest(folder.parent / "notebook-rc2/allowed_signers"), "signer")
    for name, expected in load(manifest)["files"].items():
        require(digest(folder / name) == expected, name)
    for doc in (manifest, folder / "SHA256SUMS"):
        result = subprocess.run(
            ["ssh-keygen", "-Y", "verify", "-f", key, "-I", "jmax-build",
             "-n", "jmax-build", "-s", str(doc) + ".sig"],
            input=doc.read_bytes(), capture_output=True, timeout=10,
        )
        require(result.returncode == 0, doc.name)
    for name, target in (("linux", "Linux-x86_64"), ("mac", "Darwin-arm64")):
        data = load(folder / name / "results.json")
        require(data["version"] == "0.1.34-rc.5" and data["target"] == target, target)
        runs = data["results"]
        require(len(runs) == len({r["study"] for r in runs}) == 14 and
                all(r["exit"] == 0 for r in runs), "study coverage")
        move = data["migration"]
        require(len(move["accepted"]) == 11 and len(move["rejected"]) == 5, "migration")
        require(data["binary"] == move["jmax_sha256"] == data["policy"]["transport"]["executable"]
                == data["policy"]["grants"]["native"], "engine")
        require(data["rehearsals"]["participants"] == 0, "control only")
        require(len(data["radio"]["scenarios"]) == 3, "RF")
        require(data["controller"]["octave"].endswith(
            (folder / "octave.txt").read_text().splitlines()[-1]), "Octave grid")

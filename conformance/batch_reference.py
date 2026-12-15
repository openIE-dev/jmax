"""Verify the two-host T04 run, including its independent arithmetic reference."""
import hashlib
import math
from pathlib import Path
import struct

ID = "batch-0.1.0"
MANIFEST = "95677c79fcdc12cea7ba5b48881a30c974417ea9dd080fefe7997e29373ba116"
SOURCE = Path(__file__).resolve().parents[1] / "examples/conformance/development/parallel"
LABELS = {"batch.json": "Runner manifest", "host-a.json": "First host",
          "host-b.json": "Second host", "migration.json": "Moved checkpoints"}


def require(ok, name):
    if not ok:
        raise ValueError("Invalid batch evidence for " + name)


def check(base, load, digest):
    path = base / "evidence" / ID
    manifest = path / "batch.json"
    require(manifest.is_file() and digest(manifest) == MANIFEST, "manifest")
    data = load(manifest)
    require(data["criteria"] == ["T04"] and data["cli"] == "0.1.33", "version")
    for parent, key, names in (
        (SOURCE, "files", {"Cargo.lock", "Cargo.toml", "src/main.rs", "radio.jmnb",
                           "README.md", "verify.py", "transfer.py"}),
        (path, "logs", LABELS.keys() - {"batch.json"}),
    ):
        require(set(data[key]) == names, "file set")
        for name, fingerprint in data[key].items():
            f = parent / name
            require(f.is_file() and digest(f) == fingerprint, name)
    a, b, migration = (load(path / n) for n in ("host-a.json", "host-b.json", "migration.json"))
    require(a["host"] != b["host"] and migration["source"] == a["host"] and
            migration["destination"] == b["host"], "machines")
    result = a["result"]
    require(result == b["result"] == migration["result"], "ordered reductions")
    require(0 < migration["saved"] == migration["reused"] < 128, "transfer")
    for item in (a, b):
        require(item["workers"] == [1, 6, 3, 4, 2] and item["corrupted"] == 3
                and 0 < item["reused"] == item["cancelled_after"] - 3 < 125
                and item["rejected"] == 4, "cancellation and reuse")
    v = []
    for seed in range(128, 256):
        x = (seed + 0x9e3779b97f4a7c15) % 2**64
        x = ((x ^ (x >> 30)) * 0xbf58476d1ce4e5b9) % 2**64
        x = ((x ^ (x >> 27)) * 0x94d049bb133111eb) % 2**64
        v.append(1.75 + 6 * ((x ^ (x >> 31)) >> 40) / 2**26)
    buf = struct.pack(">128d", *v)
    require(result["count"] == 128 and result["sum"] == math.fsum(v)
            and result["mean"] == math.fsum(v)/128
            and result["outputs"] == hashlib.sha256(buf).hexdigest(), "reference")
    return data

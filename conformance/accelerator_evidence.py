"""Verify recorded devices and rerun comparisons against independent controls."""
from pathlib import Path
import subprocess
import sys

ID = "accelerators-0.1.0"
ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "examples/conformance/development/accelerators"
MANIFEST = "9c7925a253674b67e00590795f03df3650cd99a3963f4444bb1376a93dc19978"
LABELS = {"manifest.json": "Manifest", "cpu.json": "Linux CPU", "metal.json": "Metal",
          "cuda.json": "CUDA", "browser.json": "WebGPU and WASM"}


def require(ok, reason):
    if not ok:
        raise ValueError("Invalid accelerator evidence for " + reason)


def check(base, load, digest):
    folder = base / "evidence" / ID
    manifest = folder / "manifest.json"
    require(manifest.is_file() and digest(manifest) == MANIFEST, "manifest")
    data = load(manifest)
    require(data["criteria"] == ["T03"] and len(data["rust"]) == 40, "scope")
    require(set(data["evidence"]) == LABELS.keys() - {"manifest.json"}, "records")
    for root, group in [(SOURCE, "source"), (ROOT / "docs/src/reference", "web"), (folder, "evidence")]:
        for name, checksum in data[group].items():
            require((root / name).is_file() and digest(root / name) == checksum, name)
    for key, platform in [("cpu", ["Linux", "x86_64"]), ("metal", ["Darwin", "arm64"]),
                          ("cuda", ["Linux", "aarch64"]), ("browser", None)]:
        record = load(folder / f"{key}.json")
        require(record.get("platform") == platform, key)
        engine = "webgpu" if key == "browser" else key
        require(record["automatic"] == engine, key)
        if platform:
            require(len(record["binary"]) == 64, "binary")
        else:
            adapter = record["adapter"]
            require(record["browser"] and adapter["vendor"] == "apple"
                    and adapter["fallback"] is False and adapter["architecture"], "browser")
        if key in ("metal", "cuda"):
            device = record["engines"][key]["719"]["report"]["execution"]
            require(("M3 Ultra" if key == "metal" else "sm_110") in device["adapter"], "device")
    run = subprocess.run([sys.executable, "-B", SOURCE / "check.py",
                          *(folder / name for name in data["evidence"])],
                         capture_output=True, text=True, timeout=30)
    require(run.returncode == 0 and run.stdout.count(" PASS ") == 4, "full replay")
    return data

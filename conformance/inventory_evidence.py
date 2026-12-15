"""Check the declaration snapshot and recompute every numerical classification."""
from pathlib import Path
import subprocess
import sys

ID = "inventory-v1"
ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "examples/conformance" / ID
MANIFEST = "f7ab8a322eefdf815bded709862b0fc8e58dae87bfe2fd7430ec312a2297fa3f"
LABELS = {"manifest.json":"Inventory manifest", "catalog.json":"Scope and exclusions",
          "controls.json":"Inputs", "native.json":"Native results", "browser.json":"Browser results",
          "interfaces.json":"CLI and MCP"}


def require(ok, reason):
    if not ok:
        raise ValueError("Invalid inventory evidence for " + reason)


def check(base, load, digest):
    folder = base / "evidence" / ID
    manifest = folder / "manifest.json"
    require(manifest.is_file() and digest(manifest) == MANIFEST, "manifest")
    data = load(manifest)
    require(data["criteria"] == ["X01"] and data["release"] == "0.1.33", "scope")
    for root, group in [(SOURCE, "source"), (folder, "evidence")]:
        for name, value in data[group].items():
            require((root / name).is_file() and digest(root / name) == value, name)
    page = ROOT / "docs/src/reference/inventory.html"
    require(page.is_file() and digest(page) == data["page"], "published view")
    require((folder/"catalog.json").read_text().replace("<",r"\u003c") in page.read_text(), "embedded data")
    require(load(SOURCE/"scope-v1.json") == load(ROOT/"conformance/scope-v1.json"), "criteria")
    require(load(folder/"interfaces.json")["sha256"] == data["engines"]["release-linux"], "executable")
    require(load(folder/"migrations.json") == load(folder.parent/"migrate-0.1.0/linux.json"), "migration")
    run = subprocess.run([sys.executable, "-B", SOURCE/"check.py", folder],
                         capture_output=True, text=True, timeout=20)
    require(run.returncode == 0 and "Checked 1060 " in run.stdout, "catalog replay")
    return data

SCIENCE_MANIFEST = "f563ce58492b831c6911edc9ed7a3b2a09f4816b9567b795e926b9d5548d59c1"


def check_references(base, load, digest):
    """Record partial X02 evidence without changing the acceptance denominator."""
    path = base / "evidence/science-v1/manifest.json"
    require(path.is_file() and digest(path) == SCIENCE_MANIFEST, "science manifest")
    info = load(path)
    require(info["criterion"] == "X02" and info["complete"] is False and
            info["credit"] == 0 and info["missing"], "partial scope")
    require(digest(base / "evidence/inventory-v1/controls.json") == info["controls"], "fixed inputs")
    for name, value in info["inputs"].items():
        file = SOURCE.parent / name
        require(file.is_file() and digest(file) == value, name)
    check = SOURCE.parent / "science-v1/check.py"
    run = subprocess.run([sys.executable, "-B", check], capture_output=True, text=True, timeout=20)
    require(run.returncode == 0 and run.stdout.count("115 inputs matched") == 4, "reference replay")

"""Check the declaration snapshot and recompute every numerical classification."""
from pathlib import Path
import subprocess
import sys

ID = "inventory-v1"
ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "examples/conformance" / ID
MANIFEST = "35a1b5bcf1e56b0f66c86b95a28cbc14c80d37bfc1fc9c3d39daae6e0191c07d"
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

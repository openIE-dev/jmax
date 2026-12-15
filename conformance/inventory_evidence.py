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


def check_limits(base, load, digest):
    """Verify a fixed partial study without certifying all entry points."""
    path = base / "evidence/limits-v1/manifest.json"
    require(path.is_file() and digest(path) == "5c54611eb9ec632561133ebef8ce93d87d5c42bff5bd21f36416fcd12e411711", "limits manifest")
    info = load(path)
    require(info["criterion"] == "U02" and info["complete"] is False and
            info["credit"] == 0 and info["missing"], "limits scope")
    folder = SOURCE.parent / "limits-v1"
    for name, sha in info["inputs"].items():
        require((folder/name).is_file() and digest(folder/name) == sha, name)
    engines = set()
    for platform in ("macos-arm64", "linux-x86_64"):
        run = load(folder / f"{platform}-limits.json")
        transport = load(folder / f"{platform}.json")
        require(run["native"] == transport["executable"] and transport["final_ping"] is True,
                "limits executable")
        require(len(set(run["cases"])) == run["cli_recovered"] == run["mcp_recovered"] == 8
                and run["session_reused"] == 10 and run["oversized_file"] == ["fmt", "run"],
                "limits recovery")
        engines.add((run["wasm"], run["bindings"]))
    require(len(engines) == 1, "different browser builds")


def check_isolation(base, load, digest):
    """Check scoped permissions evidence without certifying confinement."""
    path = base / "evidence/isolation-v1/manifest.json"
    require(path.is_file() and digest(path) == "7e52098aa241533e9fe1b8b370f182b8c0fb4eaaf21da9ee73caa0d70b156682", "isolation manifest")
    info = load(path)
    require(info["criterion"] == "U03" and info["complete"] is False and
            info["credit"] == 0 and info["missing"], "isolation scope")
    folder = SOURCE.parent / "isolation-v1"
    for name, sha in info["inputs"].items():
        require((folder/name).is_file() and digest(folder/name) == sha, name)
    for platform in ("macos-arm64", "linux-x86_64"):
        run = load(folder / f"{platform}-grants.json")
        limits = load(folder / f"{platform}-limits.json")
        transport = load(folder / f"{platform}.json")
        require(run["native"] == limits["native"] == transport["executable"]
                and transport["final_ping"] is True, "isolation executable")
        require(run["tools"] == ["export", "stats"] and run["export_json"] is True
                and run["default_denied"] == 6 and run["scoped_denied"] == 5
                and run["startup_denied"] == run["private_markers"] == 3
                and run["recovery"] is True, "permission replay")


def check_manual(base, load, digest):
    """Reconcile the same command signatures across both builds and hosts."""
    path = base / "evidence/manual-v1/manifest.json"
    require(path.is_file() and digest(path) == "d983c1b9dbbe79f590f5e4761bb51bf90b0ab93385c15e9856a5bdd631c4c66a", "manual manifest")
    info = load(path)
    require(info["id"] == "W05" and info["credit"] == 0 and info["missing"], "manual scope")
    for name, sha in info["files"].items():
        require((ROOT/name).is_file() and digest(ROOT/name) == sha, name)
    folder = SOURCE.parent / "manual-v1"
    unavailable = {"docs/src/reference/numerics.md:" + n for n in ("38.1", "39.1", "39.2", "39.3")}
    unavailable.add("docs/src/reference/simulation.md:2.2")
    expected, engines = None, set()
    for platform, arch in (("linux-x86_64", "x86_64-unknown-linux"), ("macos-arm64", "arm64-apple")):
        for build in ("preview", "release"):
            report = load(folder / f"{platform}-{build}.json")
            rows = report["cases"]
            published = build == "release"
            require(report["published"] is published and arch in report["lean"]
                    and "4.36.0" in report["lean"], "manual platform")
            engines.add(report["native"])
            signature = [(r["key"], r["source"], r["command"]) for r in rows]
            if expected is None:
                expected = signature
            require(len(rows) == len({r["key"] for r in rows}) == 141 and
                    signature == expected, "manual commands")
            missing = {r["key"] for r in rows if r["state"] == "missing viewer"}
            require(missing == (unavailable if published else set()) and
                    all(r["exit"] == 0 and r["state"] in ("pass", "missing viewer") for r in rows),
                    "manual results")
            proofs = [r["output"] for r in rows if r["command"] == "verify"]
            require(len(proofs) == 2 and all('Lean "verified"' in s for s in proofs), "manual proof")
    require(len(engines) == 4, "manual binaries")
    views = load(folder / "viewer.json")
    require(len(views) == 4 and {(r["run"], r["width"]) for r in views} ==
            {(host, width) for host in ("fw1", "macpeer") for width in (390, 1350)}, "viewer runs")
    for view in views:
        require(view["errors"] == [] and view["panels"] ==
                {"dist": 2, "flow": 1, "playground": 1, "descent": 1, "spec": 1}, "viewer panels")


def check_engineer(base, load, digest):
    """Check the observer's control without awarding human trial credit."""
    import math
    path = base / "evidence/engineer-v1/manifest.json"
    require(path.is_file() and digest(path) == "e2a0b72c0f86ac1cbc633185490b775b07597f033629e7d64076555fbad7eebb", "engineer manifest")
    info = load(path)
    require(info["criterion"] == "W03" and info["credit"] == 0 and
            info["independent_reproduction"] is False, "engineering scope")
    folder = SOURCE.parent / "engineer-v1"
    for name, sha in info["files"].items():
        require((folder/name).is_file() and digest(folder/name) == sha, name)
    target = [0.4, 0.2, 2, 0.76, 0.9424, 1.328, 0.14, 0.1728,
              0.14/0.76, 0.1728/0.9424, 1536*0.9424/0.1728]
    for platform in ("linux-x86_64", "macos-arm64"):
        run = load(folder / f"{platform}.json")
        preview = load(SOURCE.parent / "manual-v1" / f"{platform}-preview.json")
        require(run["engine"] == preview["native"] and
                run["notebook"] == digest(folder / "reference.jmnb"), "engineering builds")
        for field in ("observed", "reference"):
            require(len(run[field]) == len(target) and all(
                math.isclose(x, y, rel_tol=1e-9, abs_tol=1e-10)
                for x, y in zip(run[field], target)), "engineering model")

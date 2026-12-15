"""Check the 0.1.17 matrix study separately from the previous baseline."""
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples" / "matrix"))
try:
    import verify
finally:
    sys.path.pop(0)


def check_study(base, meta, load, digest, validate_web):
    check = verify.check
    check(meta["version"] == "0.1.17" and meta["scope"] == digest(base / "scope-v1.json"),
          "Unexpected matrix release or scope")
    path = base / "evidence" / meta["version"]
    tag = meta["web"][:12]
    files = {"matrix.log", "matrix-browser.json", "matrix-native.json", "matrix-wasm.json", "SHA256SUMS",
             f"web-{tag}.txt", f"live-{tag}.txt", f"site-{tag}.log",
             f"pdf-{tag}.log", f"nbformat-{tag}.log", f"example-{tag}.ipynb"}
    check(set(meta["files"]) == files, "Incomplete matrix receipt")
    for name in files:
        check((path / name).is_file() and digest(path / name) == meta["files"][name],
              f"Changed matrix evidence {name}")
    logs = {f: (path / f).read_text().splitlines() for f in files if not f.endswith(".json")}
    lines = logs["matrix.log"]
    for key in ("rust", "web", "release"):
        check(re.fullmatch("[0-9a-f]{40}", meta[key]), "Invalid revision")
    check(lines[:4] == ["Rust " + meta["rust"], "Web revision " + meta["web"], "Public " + meta["release"],
                        meta["wasm"] + "  jmax_wasm_bg.wasm"], "Matrix build mismatch")
    for name in ("grid.jm", "factors.jm", "reference.jl", "reference.csv", "verify.py"):
        check(digest(verify.ROOT / name) + "  examples/matrix/" + name in lines, "Changed matrix study")
    for marker in ("jmax 0.1.17 / Julia 1.11.9", "PASS WASM 14 fresh and repeated matrix studies, 12 errors with recovery",
                   "PASS WASM Julia values, shape, sparse residuals and conditioning"):
        check(lines.count(marker) == 1, "Missing matrix comparison")
    binaries = set()
    for target in ("x86_64-unknown-linux-gnu", "aarch64-unknown-linux-gnu", "aarch64-apple-darwin",
                   "x86_64-apple-darwin", "x86_64-pc-windows-msvc"):
        suffix = ".zip" if "windows" in target else ".tar.gz"
        archive = f"  jmax-0.1.17-{target}{suffix}"
        matches = [s for s in logs["SHA256SUMS"] if s.endswith(archive)]
        check(len(matches) == 1 and matches[0] in lines, "Missing matrix archive")
        prefix = target + " PASS 14 matrix studies against Julia and reconstruction checks, 12 rejections "
        hashes = [s[len(prefix):] for s in lines if s.startswith(prefix)]
        check(len(hashes) == 1 and re.fullmatch("[0-9a-f]{64}", hashes[0]), "Missing native matrix run")
        binaries.add(hashes[0])
    check(len(binaries) == 5, "Duplicate matrix binary")
    for key in ("L03", "L04"):
        validate_web(logs, meta, key)
    site = f"site-{tag}.log"
    check("PASS " + meta["wasm"] + " https://charlot-lang.dev/wasm/jmax_wasm_bg.wasm" in logs[site],
          "Unpublished matrix kernel")
    reference = verify.references()
    for platform in ("native", "wasm"):
        verify.validate(load(path / f"matrix-{platform}.json"), reference)
    captures = load(path / "matrix-browser.json")
    check(set(captures) == {"web-390", "web-1350", "live-390", "live-1350"}, "Missing matrix viewport")
    labels = {"matrix.log": "Platform checks", "matrix-native.json": "Native results",
              "matrix-wasm.json": "WebAssembly results", "matrix-browser.json": "Studio exports",
              site: "Deployed files"}
    for key, capture in captures.items():
        stage, width = key.split("-")
        report = f"{stage}-{tag}.txt"
        labels[report] = "Candidate tests" if stage == "web" else "Production tests"
        marker = f"PASS matrices {width} CSR, LU, permutation, LDLT, Jacobi CG, iteration limit, condition warning and exports"
        check(logs[report].count(marker) == 1 and capture["kernel"] == meta["kernel"]
              and "Kernel URL revision PASS " + meta["kernel"] in logs[report], "Matrix browser mismatch")
        verify.validate_browser(capture, reference)
        check(capture == captures["web-390"], "Studio results changed across deployments or widths")
    return labels

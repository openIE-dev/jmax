"""Recheck the recorded A03 study against the release and its pinned example sources."""
from pathlib import Path

VERSION = "0.1.32"
PIN = "4b06689c78afeec9c1f856a6762d197dd856191d4148c3138ea6af9e6998d33d"
KERNEL = "2a9e341dcab96e150182514755660c48d4f3a6867c18b6463a302b8e6ffe391b"
SOURCE = Path(__file__).resolve().parents[1] / "examples/conformance/development"
LABELS = {
    "recovery.json": "Study revisions and hashes",
    "native-recovery.json": "Five native builds",
    "kernel-recovery.log": "Julia and kernel checks",
    "studio-recovery.log": "Live error and retry",
    "candidate-recovery.log": "Candidate checks",
    "live-recovery.log": "Live checks",
    "site-recovery.log": "Published files",
    "SHA256SUMS": "Release checksums",
}


def check(base, load, digest):
    folder = base / "evidence" / VERSION
    manifest = folder / "recovery.json"

    def require(ok, what):
        if not ok:
            raise ValueError("Invalid A03 evidence for " + what)

    require(digest(manifest) == PIN, "release identity")
    meta = load(manifest)
    require(meta["version"] == VERSION and set(meta["evidence"]) == LABELS.keys() - {"recovery.json"}, "files")
    for name, expected in meta["evidence"].items():
        require(digest(folder / name) == expected, name)
    for source, expected in meta["examples"].items():
        require(digest(SOURCE / source) == expected, source)
    native = load(folder / "native-recovery.json")
    targets = {"x86_64-pc-windows-msvc"} | {
        f"{arch}-{os}" for arch in ("x86_64", "aarch64") for os in ("apple-darwin", "unknown-linux-gnu")
    }
    require(set(native) == targets and len({r["sha256"] for r in native.values()}) == 5, "platforms")
    archives = (folder / "SHA256SUMS").read_text().splitlines()
    for target, run in native.items():
        ext = ".zip" if "windows" in target else ".tar.gz"
        require(any(s.endswith(f"  jmax-{VERSION}-{target}{ext}") for s in archives), target)
        require(run["checks"][0] == "PASS exceptions 17 cases, stack locations, lexical capture, recursion, rollback and recovery"
                and run["checks"][-1] == "PASS 47 array scripts against Julia, 19 rejections " + run["sha256"], target)
    kernel = (folder / "kernel-recovery.log").read_text()
    require(kernel.count("WASM " + KERNEL) == 4 and "PASS 297 Julia cases, 891 exact scalar comparisons" in kernel
            and "PASS exceptions, exact stack, lexical scope, recursion, rollback, retry, nested rethrow" in kernel, "kernel")
    site = (folder / "site-recovery.log").read_text()
    require("68 of 68 matched" in site and "PASS " + KERNEL in site, "live kernel")
    replay = (folder / "studio-recovery.log").read_text()
    for width in ("390", "1350"):
        require("PASS Studio upload, diagnostic, no rejected value and next run " + width in replay, width)
        for mode in ("candidate", "live"):
            lines = (folder / (mode + "-recovery.log")).read_text().splitlines()
            for title in ("Numeric closure capture, factory, arity and recovery",
                          "Assertions, discarded calls, locations and recovery",
                          "Exceptions, exact stack, rollback, retry, nested catch and recursion"):
                require(lines.count(title + " PASS " + width) == 1, mode)
    return meta

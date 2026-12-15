"""Check native, Studio and source-level evidence for A05."""
import hashlib
from pathlib import Path

VERSION = "0.1.33"
PIN = "c5ca555ed3b235f11c28ef91a5a73a12ad6617132bbb1e5622bcde2256140eb8"
KERNEL = "7182d2f328630bee103a474171828a5483e8a43aea6efcb5b7b36524016ebdcd"
SOURCE = Path(__file__).resolve().parents[1] / "examples/conformance/development/format"
LABELS = {
    "format.json": "Module study and revisions",
    "native-format.json": "CLI replay on five platforms",
    "kernel-format.log": "Token locations and evaluations",
    "rechecked-format.log": "Candidate editor",
    "live-format.log": "Deployed editor",
    "studio-format.log": "Independent browser replay",
    "site-format.log": "Deployed files",
    "downloads.sha256": "Installer and archive digests",
}


def check(base, load, digest):
    folder = base / "evidence" / VERSION
    manifest = folder / "format.json"

    def require(ok, what):
        if not ok:
            raise ValueError("Invalid A05 evidence for " + what)

    require(digest(manifest) == PIN, "release identity")
    meta = load(manifest)
    require(meta["version"] == VERSION and set(meta["evidence"]) == LABELS.keys() - {"format.json"}, "files")
    for name, expected in meta["evidence"].items():
        require(digest(folder / name) == expected, name)
    for source, expected in meta["examples"].items():
        require(digest(SOURCE / source) == expected, source)
    native = load(folder / "native-format.json")
    targets = {"x86_64-pc-windows-msvc"} | {
        f"{arch}-{os}" for arch in ("x86_64", "aarch64") for os in ("apple-darwin", "unknown-linux-gnu")
    }
    require(set(native) == targets and len({r["sha256"] for r in native.values()}) == 5, "platforms")
    archives = (folder / "downloads.sha256").read_text().splitlines()
    for target, run in native.items():
        ext = ".zip" if "windows" in target else ".tar.gz"
        require(any(s.endswith(f"  jmax-{VERSION}-{target}{ext}") for s in archives), target)
        require(run["checks"][0] == "PASS format 56 modules, 5595 anchors, 986 edits, CLI status, numeric replay and diagnostic remap " + run["sha256"]
                and run["checks"][-1] == "PASS 47 array scripts against Julia, 19 rejections " + run["sha256"], target)
    kernel = (folder / "kernel-format.log").read_text()
    require(digest(folder / "kernel-format.log") == digest(SOURCE / "kernel.log"), "public replay")
    require(kernel.startswith("WASM " + KERNEL + "\n") and "PASS 257 generated inputs" in kernel
            and "PASS exact diagnostic remap" in kernel and "PASS 5 rejected inputs" in kernel, "kernel")
    corpus = load(SOURCE / "corpus.json")
    seen = set()
    spans = edits = 0
    for line in kernel.splitlines():
        if line.startswith("MODULE "):
            _, name, before, after, count, n = line.split()
            require(name in corpus and name not in seen, name)
            seen.add(name)
            require(hashlib.sha256(corpus[name].encode()).hexdigest() == before, name)
            require((before == after) == (int(n) == 0) and int(count) > 0, name)
            spans += int(count)
            edits += int(n)
    require(seen == set(corpus) and (len(seen), spans, edits) == (56, 5595, 986), "corpus totals")
    site = (folder / "site-format.log").read_text()
    require("70 of 70 matched" in site and "PASS " + KERNEL in site, "deployment")
    for mode in ("rechecked", "live", "studio"):
        lines = (folder / (mode + "-format.log")).read_text().splitlines()
        for width in ("390", "1350"):
            require(lines.count("Format, undo, shortcut, save, diagnostic locations and recovery PASS " + width) == 1, mode)
    return meta

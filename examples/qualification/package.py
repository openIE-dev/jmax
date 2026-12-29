"""Make reproducible USTAR kits from the published examples and staged binaries."""
import argparse
from pathlib import Path
import tarfile
from run import ROOT, BINARIES, SUITES, VERSION, sha
from extra import MIGRATORS

STUDIES = {name.split("/")[0] for name in SUITES} | {"hybrid", "qualification"}
STUDIES.update("conformance/" + name for name in (
    "development/migration", "rf-window-v1", "engineer-v1", "sessions-v1",
    "isolation-v1", "mcp-limits-v1",
))


def package(inputs, output, os_name, target):
    files = {"README.md": ROOT / "qualification/README.md"}
    for name in ("LICENSE-MIT", "LICENSE-APACHE", "COPYRIGHT"):
        files[name] = ROOT.parent / name
    for name in ("NOTICES.txt", "MIGRATION-NOTICES.txt", "inventory.json", "origins.json"):
        files[name] = inputs / name
    for name, pins in (("jmax", BINARIES), ("jmax-migrate", MIGRATORS)):
        path = inputs / os_name / name
        if sha(path) != pins[target]:
            raise ValueError(f"Unexpected {name} binary for {target}")
        files["bin/" + name] = path
    for study in STUDIES:
        for path in (ROOT/study).rglob("*"):
            rel = path.relative_to(ROOT)
            if any(p.startswith(".") or p in ("target", "__pycache__") for p in rel.parts):
                continue
            if path.is_symlink():
                raise ValueError(f"Unexpected link {rel}")
            if path.is_file() and path.suffix != ".pyc":
                files["examples/" + rel.as_posix()] = path
    archive = output / f"jmax-study-kit-{VERSION}-{target.lower()}.tar"
    with tarfile.open(archive, "w", format=tarfile.USTAR_FORMAT) as tar:
        for name, path in sorted(files.items()):
            info = tarfile.TarInfo("jmax-study-kit/" + name)
            info.size = path.stat().st_size
            info.mode = 0o755 if name.startswith("bin/") else 0o644
            with path.open("rb") as source:
                tar.addfile(info, source)
    print(sha(archive), archive.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    package(args.inputs, args.output, "linux", "Linux-x86_64")
    package(args.inputs, args.output, "mac", "Darwin-arm64")

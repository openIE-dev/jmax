"""Package the stable and preview projects with their respective signed sample catalogs."""
from pathlib import Path
import argparse
import hashlib
import json
import zipfile

HERE = Path(__file__).resolve().parent
EXAMPLES = HERE.parents[1]
PREVIEW = "0.1.34-rc.5"


def build(dest):
    entries = {"README.md": (HERE / "START.md").read_bytes()}
    for license in ("COPYRIGHT", "LICENSE-MIT", "LICENSE-APACHE"):
        entries[license] = (EXAMPLES.parent / license).read_bytes()
    for study in ("packages", "composition"):
        root = EXAMPLES / study
        for version in ("0.1.33", PREVIEW):
            prefix = version + "/" + study + "/"
            for file in sorted(root.rglob("*")):
                rel = file.relative_to(root)
                if any(p.startswith(".") or p == "__pycache__" for p in rel.parts):
                    continue
                if not file.is_file() or file.suffix not in {
                    ".py", ".jl", ".toml", ".json", ".jm", ".sh", ".hex", ".jmx", ".csv"
                }:
                    continue
                content = file.read_bytes()
                if version == PREVIEW:
                    if rel.parts[0] == "catalog":
                        content = (HERE/"catalogs"/study/Path(*rel.parts[1:])).read_bytes()
                    elif file.name == "JMax.json":
                        # Preserve the deliberately incompatible >=2.0.0 negative case.
                        content = content.replace(b">=0.1.16, <0.2.0", b"=0.1.34-rc.5")
                entries[prefix + rel.as_posix()] = content
    for path, content in entries.items():
        if path.endswith(".jmx"):
            package = json.loads(content)["payload"]
            m = package["manifest"]
            root = path.split("/catalog/")[0] + "/sources/" + m["name"]
            if "/packages/" in path:
                root += "-" + m["version"]
            manifest = json.loads(entries[root + "/JMax.json"])
            manifest["targets"].sort()
            if m != manifest or package["source"] != entries[root + "/lib.jm"].decode():
                raise ValueError("Catalog and source differ in " + path)
    with zipfile.ZipFile(dest, "x") as archive:
        for name, body in sorted(entries.items()):
            info = zipfile.ZipInfo("jmax-projects/" + name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, body)
    print(hashlib.sha256(dest.read_bytes()).hexdigest(), dest.name)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    build(p.parse_args().output)

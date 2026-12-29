"""Execute the published instructions on fresh projects, with reviewed code blocks only."""
from pathlib import Path
import argparse
import hashlib
import json
import math
import os
import re
import subprocess
import tempfile
import zipfile


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def blocks(file, lang, expected):
    pins = {
        "packages.md": "ac16495523e802722da00ebf6234c73b2109d700a29c8ac6f90c8d4f296bda3d",
        "composition.md": "0c2351bfbd5bd37d55b9c76b19468ab8d2eba98249c82e301acb4e602cabdd20",
        "interop.md": "aab863c61431e6c6219c1d3c68f2699a58d22346143474d67795b02084f5b25a",
        "README.md": "500389da89df0836a9d46d6e25b2560afabfd4ed3b0ee1ced52a3837866836f0",
    }
    if digest(file) != pins[file.name]:
        raise ValueError("Review changes before running " + file.name)
    parts = re.findall("^\x60{3}" + lang + "\n(.*?)^\x60{3}$", file.read_text(), re.S|re.M)
    if len(parts) != expected:
        raise ValueError("Review changed instructions in " + file.name)
    return "\n".join(parts)


def replay(archive, sdk, tool, engines):
    if digest(archive) != "776ace99c0d4ac9bb27f50adf0b6a122e977705b2edccb227dfb0fc2e34c3ad1":
        raise ValueError("Unrecognized project archive")
    docs = Path(__file__).resolve().parents[3] / "docs/src/reference"
    records = {}
    for version, engine in zip(("0.1.33", "0.1.34-rc.5"), engines, strict=True):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            env = dict(HOME=tmp, TMPDIR=tmp, PATH=str(home)+":/usr/bin:/bin",
                       PYTHONDONTWRITEBYTECODE="1", LC_ALL="C")
            (home/"jmax").symlink_to(engine)
            (home/"jmax-pkg").symlink_to(tool)
            with zipfile.ZipFile(archive) as z:
                z.extractall(home)
            root = home/"jmax-projects"
            def shell(script, where):
                return subprocess.check_output(["/bin/sh", "-eu"], cwd=where, input=script,
                                               text=True, env=env, timeout=90)
            output = shell(blocks(root/"README.md", "sh", 3), root)
            project = root/version
            if not (project/"packages/restored/JMax.lock").is_file():
                raise ValueError("Wrong project selected")
            if output.count("304.0") < 2:
                raise ValueError("Solar replay mismatch")
            if not (project/"composition/combined.jm").is_file():
                raise ValueError("Source export missing")
            with zipfile.ZipFile(archive) as z:
                z.extractall(home/"manual")
            copy = home/"manual/jmax-projects"/version
            snippets = {}
            for chapter, count in (("packages", 1), ("composition", 2)):
                path = docs/(chapter+".md")
                text = blocks(path,"sh",count)
                # Julia and the six longer profile checks are run independently.
                if chapter == "composition":
                    text = text.split("python3 check.py")[0]
                result = shell(text,copy/chapter)
                if chapter == "packages" and result.count("304.0") < 2:
                    raise ValueError("Restored value")
                if chapter == "composition" and "1.0" not in result:
                    raise ValueError("Sensitivity")
                snippets[chapter] = digest(path)
            records[version] = dict(solar_w=304, restored_w=304, sensitivity=1, docs=snippets)
    code = blocks(docs/"interop.md", "python", 2)
    rows = subprocess.check_output(["python3","-I","-B","-"], cwd=sdk, text=True,
                                   input=code, timeout=20).splitlines()
    if json.loads(rows[0]) != [192,60,6] or not math.isclose(float(rows[1]),35.00304964529791,abs_tol=1e-10,rel_tol=0):
        raise ValueError("SDK output")
    records["sdk"] = dict(groups=json.loads(rows[0]), prediction=float(rows[1]), docs=digest(docs/"interop.md"))
    return records


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("projects", "sdk", "companion", "stable", "preview"):
        parser.add_argument(key,type=Path)
    a = parser.parse_args()
    print(json.dumps(replay(a.projects, a.sdk, a.companion.resolve(),
                            [a.stable.resolve(), a.preview.resolve()]), indent=2))

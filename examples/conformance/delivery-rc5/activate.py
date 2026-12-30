"""Activate one pinned version or check the active executable in an isolated slot."""
from pathlib import Path
import hashlib
import json
import sys
from install import activate

here = Path(__file__).resolve().parent
matrix = json.loads((here/"matrix.json").read_text())
if sys.argv[1:] not in (["install"], ["rollback"], ["status"]):
    raise SystemExit("Use activate.py install, rollback or status")
action = sys.argv[1]
if action == "status":
    exe = Path.home()/".local/share/jmax-preview/jmax"
    for version, row in matrix["versions"].items():
        if (exe.is_symlink() and exe.readlink() == Path(version)/"jmax"
                and exe.is_file() and not exe.parent.joinpath(version).is_symlink()
                and not (exe.parent/version/"jmax").is_symlink()
                and exe.stat().st_size < 64*1024*1024
                and hashlib.sha256(exe.read_bytes()).hexdigest() == row["binary"]):
            print("Verified", version)
            break
    else:
        raise SystemExit("No verified installation for this kit")
else:
    activate(here/matrix["versions"]["0.1.33" if action=="rollback" else "0.1.34-rc.5"]["file"], action)

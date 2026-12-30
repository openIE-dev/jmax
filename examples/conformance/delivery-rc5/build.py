"""Produce deterministic offline installers from the four published release files."""
from pathlib import Path
import hashlib
import io
import json
import sys
import tarfile

here = Path(__file__).resolve().parent
evidence = here.parents[2]/"conformance/evidence"
native = evidence/"notebook-rc5"
sys.path.insert(0, str(native))
from install import PINS, TARGETS

src, dest = map(Path, sys.argv[1:])
dest.mkdir(parents=True, exist_ok=True)
for host, target in (("linux", TARGETS["Linux","x86_64"]), ("mac", TARGETS["Darwin","arm64"])):
    api = json.loads((evidence/"continuity-rc5"/host/"api.json").read_text())
    files = {f: (native/f).read_bytes() for f in ("install.py","cycle.py","window.jmnb")}
    for f in ("activate.py","README.md"):
        files[f]=(here/f).read_bytes()
    for v, suffix in (("0.1.33",".tar.gz"), ("0.1.34-rc.5",".tar")):
        name = f"jmax-{v}-{target}{suffix}"
        data = (src/name).read_bytes()
        if hashlib.sha256(data).hexdigest() != PINS[name]:
            raise ValueError("Release file changed " + name)
        api["versions"][v].update(file=name, archive=PINS[name])
        files[name]=data
    api["target"]=target
    files["matrix.json"]=(json.dumps(api,sort_keys=True,indent=2)+"\n").encode()
    out=dest/f"jmax-recovery-0.1.34-rc.5-{target}.tar"
    with tarfile.open(out,"w",format=tarfile.USTAR_FORMAT) as bundle:
        for name, data in sorted(files.items()):
            info=tarfile.TarInfo("jmax-recovery/"+name)
            info.size=len(data)
            bundle.addfile(info,io.BytesIO(data))
    print(hashlib.sha256(out.read_bytes()).hexdigest(),out.name)

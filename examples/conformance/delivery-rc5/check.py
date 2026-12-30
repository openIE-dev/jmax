"""Exercise the built distribution, including recovery and the CLI/MCP surfaces."""
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tarfile
import tempfile

root = Path(__file__).resolve().parents[3]
host, target = {("Darwin","arm64"): ("mac","aarch64-apple-darwin"),
                ("Linux","x86_64"): ("linux","x86_64-unknown-linux-gnu")}[platform.system(),platform.machine()]
archive = Path(sys.argv[1])/f"jmax-recovery-0.1.34-rc.5-{target}.tar"

def require(ok, name):
    if not ok:
        raise ValueError(name)

with tempfile.TemporaryDirectory(prefix="JMax recovery ") as tmp:
    work = Path(tmp)
    with tarfile.open(archive) as bundle:
        for item in bundle:
            require(item.isfile() and item.name == "jmax-recovery/"+Path(item.name).name, "member")
            with (work/Path(item.name).name).open("xb") as out:
                out.write(bundle.extractfile(item).read())
    def run(*args, success=True):
        p=subprocess.run([sys.executable, "-B", *args], cwd=work, timeout=90, text=True,
                         env=dict(HOME=tmp, PATH="/usr/bin:/bin", LANG="C"),
                         capture_output=True)
        require((p.returncode==0)==success, (args,p.stderr[:300]))
        return p.stdout
    cycle=json.loads(run("cycle.py",work,work))
    expected=root/"conformance/evidence"
    require(cycle==json.loads((expected/"notebook-rc5"/host/"cycle.json").read_text()),"cycle")
    run("activate.py","status",success=False)
    slot=work/".local/share/jmax-preview"
    for action, version in (("install","0.1.34-rc.5"),("rollback","0.1.33"),("install","0.1.34-rc.5")):
        run("activate.py",action)
        require(run("activate.py","status").strip()=="Verified "+version,action)
    def script(name):
        return root/"examples/conformance/continuity-rc5"/(name+".py")
    preview=slot/"0.1.34-rc.5/jmax"
    report=json.loads(run(script("compatibility"),slot/"0.1.33/jmax",preview))
    perms=json.loads(run(script("permissions"), preview))
    for name, data in (("api",report),("permissions",perms)):
        require(data==json.loads((expected/"continuity-rc5"/host/(name+".json")).read_text()),name)
    preview.write_bytes(b"changed")
    run("activate.py","status",success=False)
    run("activate.py","install",success=False)
    run("activate.py","rollback")
    require(run("activate.py","status").strip()=="Verified 0.1.33","restore")
    print("PASS", target, "install, status, rollback, tamper rejection, recovery, notebook, 99 commands, 92 schemas, 8372 denials")

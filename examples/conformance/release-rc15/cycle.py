"""Exercise the release installer in a clean temporary home without network downloads."""
from pathlib import Path
import os, subprocess, sys, json, tempfile, platform, hashlib
from install import TARGETS
def check(ok):
    if not ok: raise RuntimeError("Preview installation failed")
target=TARGETS[platform.system(),platform.machine()]
preview=Path(sys.argv[1])/("jmax-0.1.34-rc.15-"+target+".tar")
stable=Path(sys.argv[2])/("jmax-0.1.33-"+target+".tar.gz")
steps=[]
with tempfile.TemporaryDirectory() as d:
    home=Path(d)
    env=dict(HOME=d,PATH="/usr/bin:/bin",LANG="C")
    exe=home/".local/share/jmax-preview/jmax"
    def run(action, archive, success=True):
        p=subprocess.run([sys.executable,"-B","install.py",action,archive],env=env,timeout=30,capture_output=True)
        if (p.returncode==0)!=success: raise RuntimeError(p.stderr[:500])
    for i,archive in enumerate([stable,preview,stable,preview]):
        run("install" if archive==preview else "rollback",archive)
        version=subprocess.check_output([exe,"--version"],env=env,text=True).strip()
        check(version==("jmax 0.1.34-rc.15" if archive==preview else "jmax 0.1.33"))
        steps.append(dict(version=version,sha256=hashlib.sha256(exe.read_bytes()).hexdigest()))
        if archive==preview:
            rows=[json.loads(line) for line in subprocess.check_output([exe,"notebook","window.jmnb","--fresh","--json"],env=env).splitlines()]
            check(len(rows)==9 and all(r["ok"] for r in rows))
            energy=rows[-1]["result"]["numeric"]
            check(abs(energy-6.6475)<1e-10)
            steps[-1]["joules"]=energy
        before=exe.resolve()
        bad=home/"bad"
        bad.write_bytes(preview.read_bytes()[:-1])
        run("install",bad,False)
        check(exe.resolve()==before)
    older=exe.parent/"0.1.33/jmax"
    older.write_bytes(b"changed")
    run("rollback",stable,False)
    check(exe.resolve()==before and not (home/".local/bin").exists())
    exe.unlink()
    check(not exe.is_symlink())
print(json.dumps(dict(target=target,steps=steps,rejected=5),indent=2))

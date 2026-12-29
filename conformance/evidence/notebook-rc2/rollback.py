"""Exercise a CLI update and rollback without touching a real installation."""
import hashlib, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

def check(x):
    if not x:
        raise ValueError("Unexpected installation state")

def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()

def exercise(old, new, book):
    with tempfile.TemporaryDirectory() as root:
        d = Path(root)
        home = d / "home"
        home.mkdir()
        env = dict(HOME=str(home),PATH="/usr/bin:/bin",LANG="C")
        active = d/"jmax"
        reports = []
        for edition, exe in [("rc.1",old), ("rc.2",new), ("rc.1",old), ("rc.2",new)]:
            target = d/edition
            if not target.exists():
                shutil.copy2(exe,target)
            check(sha(target)==sha(exe))
            staged = d/"next"
            staged.symlink_to(target)
            staged.replace(active)
            def read(*args):
                return subprocess.check_output([active,*args],cwd=d,env=env,text=True,timeout=30)
            version=read("--version").strip()
            check(version=="jmax 0.1.34-"+edition)
            records=[json.loads(line) for line in read("notebook",book,"--fresh","--json").splitlines()]
            check(len(records)==9 and all(r["ok"] for r in records))
            value=records[-1]["result"]["numeric"]
            check(abs(value-6.6475)<1e-10)
            reports.append(dict(version=version,sha256=sha(active),joules=value))
        active.unlink()
        for edition in ("rc.1","rc.2"):
            (d/edition).unlink()
        check(not active.is_symlink() and not active.exists())
        return reports

if __name__=="__main__":
    print(json.dumps(exercise(*(Path(s).resolve() for s in sys.argv[1:])),indent=2))

"""Offline JMax preview installer. Use with an archive from the release page."""
import argparse, hashlib, io, os, platform, subprocess, tarfile, tempfile
from pathlib import Path

TARGETS={
    ("Darwin","arm64"):"aarch64-apple-darwin",
    ("Linux","x86_64"):"x86_64-unknown-linux-gnu",
}
PINS={
    "jmax-0.1.34-rc.12-aarch64-apple-darwin.tar":"5c658826a5d3fc6f0f16c9cea2ad3173d97a696bd88f1a8bcd100c44f15ccbff",
    "jmax-0.1.34-rc.12-x86_64-unknown-linux-gnu.tar":"fff682b3fc503d3c3279e5646b3fc20cf8af411076c7d2b44a7549851c04822b",
    "jmax-0.1.33-aarch64-apple-darwin.tar.gz":"14e80397d5fa85b82a11255b113f3a224cb7662e33e922d80502082022445ad3",
    "jmax-0.1.33-x86_64-unknown-linux-gnu.tar.gz":"a45b901d85c0f7ab108d0be73131fee070cbcceaaa397d26ca3252450a753879",
}

def require(ok,reason):
    if not ok: raise SystemExit(reason)

def activate(archive,action):
    triple=TARGETS.get((platform.system(),platform.machine()))
    require(triple,"Supported hosts are Apple silicon and Linux x86-64.")
    version,ext=("0.1.33",".tar.gz") if action=="rollback" else ("0.1.34-rc.12",".tar")
    stem=f"jmax-{version}-{triple}"
    with archive.open("rb") as src:
        data=src.read(32*1024*1024)
    require(hashlib.sha256(data).hexdigest()==PINS[stem+ext],"Wrong platform, version or checksum.")
    root=Path.home()/".local/share/jmax-preview"
    root.mkdir(parents=True,exist_ok=True,mode=0o700)
    require(not root.is_symlink() and root.stat().st_uid==os.getuid() and not (root.stat().st_mode&0o022),
            "Use a private preview directory.")
    active=root/"jmax"
    require(active.is_symlink() or not active.exists(),"Refusing to overwrite an existing file.")
    with tempfile.TemporaryDirectory(dir=root) as d:
        stage=Path(d)/"files"
        stage.mkdir()
        with tarfile.open(fileobj=io.BytesIO(data)) as tar:
            for member in tar:
                if member.isdir(): continue
                name=Path(member.name).name
                require(member.isfile() and member.name==stem+"/"+name,"Invalid member.")
                dest=stage/name
                with dest.open("xb") as f: f.write(tar.extractfile(member).read())
                dest.chmod(0o755 if name=="jmax" else 0o644)
        exe=stage/"jmax"
        if platform.system()=="Darwin":
            subprocess.run(["/usr/bin/codesign","--verify","--strict",exe],check=True)
        require(subprocess.check_output([exe,"--version"],timeout=15,text=True).strip()=="jmax "+version,
                "Version check failed.")
        slot=root/version
        if slot.exists() or slot.is_symlink():
            require(slot.is_dir() and not slot.is_symlink() and
                    all(not (slot/p.name).is_symlink() and (slot/p.name).is_file() and
                        (slot/p.name).read_bytes()==p.read_bytes() for p in stage.iterdir())
                    and os.access(slot/"jmax",os.X_OK),"Existing version has changed. Move it aside before reinstalling.")
        else: stage.rename(slot)
        pointer=Path(d)/"activate"
        pointer.symlink_to(Path(version)/"jmax")
        pointer.replace(active)
    print(f"JMax {version} active at {active}")

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=["install","rollback"])
    parser.add_argument("archive",type=Path)
    options=parser.parse_args()
    activate(options.archive,options.action)

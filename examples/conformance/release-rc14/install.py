"""Offline JMax preview installer. Use with an archive from the release page."""
import sys, argparse, hashlib, io, os, platform, subprocess, tarfile, tempfile
from pathlib import Path

TARGETS={
    ("Darwin","arm64"):"aarch64-apple-darwin",
    ("Linux","x86_64"):"x86_64-unknown-linux-gnu",
}
PINS={
    "jmax-0.1.34-rc.14-aarch64-apple-darwin.tar":"54607667b5a804f2c3f8f8f0faa2be4b3d40d64ce76914007ccd52b8d553ffc9",
    "jmax-0.1.34-rc.14-x86_64-unknown-linux-gnu.tar":"03f438d3281213a1f9032bf5769a873a93bf4b2004a188f6a67a932e19e2ec14",
    "jmax-0.1.33-aarch64-apple-darwin.tar.gz":"14e80397d5fa85b82a11255b113f3a224cb7662e33e922d80502082022445ad3",
    "jmax-0.1.33-x86_64-unknown-linux-gnu.tar.gz":"a45b901d85c0f7ab108d0be73131fee070cbcceaaa397d26ca3252450a753879",
}

def require(ok,reason):
    if not ok: raise SystemExit(reason)

def activate(archive,action):
    triple=TARGETS.get((platform.system(),platform.machine()))
    require(triple,"Supported hosts are Apple silicon and Linux x86-64.")
    version,ext=("0.1.33",".tar.gz") if action=="rollback" else ("0.1.34-rc.14",".tar")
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
        stage.mkdir(mode=0o700)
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

# Never silently fall back to direct execution or an older active release.
BINARIES = {
    'x86_64-unknown-linux-gnu': '8a195f41ef79b2a0d16694020b8bb8eb048d024e12cd67d5f5150d5e03c487c8',
    'aarch64-apple-darwin': '4a14fb5ac8146e552e0e52c4a9fc547898ec5792cf5fb265d99ae0e61452e3c1',
}


def run_isolated(args):
    """Only explicit regular file grants and bounded native runner options."""
    require(sys.flags.isolated, "Use python3 -I install.py run [OPTIONS] -- COMMAND")
    key = TARGETS.get((platform.system(), platform.machine()))
    require(key in BINARIES, "Unsupported platform.")
    root = Path.home()/".local/share/jmax-preview"
    target = Path("0.1.34-rc.14/jmax")
    active = root/"jmax"
    require(active.is_symlink() and active.readlink() == target, "Install this preview first.")
    exe = root/target
    for node in (root, exe.parent, exe):
        require(not node.is_symlink() and node.stat().st_uid == os.getuid() and
                not node.stat().st_mode & 0o022, "Use a private installation.")
    require(exe.is_file() and exe.stat().st_size < 32*1024*1024 and
            hashlib.sha256(exe.read_bytes()).hexdigest() == BINARIES[key], "Preview binary changed.")
    i = 0
    while i < len(args) and args[i] != '--':
        if args[i] == '--stream':
            i += 1
            continue
        require(args[i] in ('--input','--input-bytes','--output-bytes','--heap-bytes','--work','--depth')
                and i+1 < len(args) and args[i+1] != '--', "Invalid isolated runner option.")
        i += 2
    require(i < len(args), "Separate permissions and command with --")
    # No host execution paths, inherited service credentials or automatic tool grants.
    os.execve(exe, [str(exe), '--isolate', *args], {'PATH': '', 'LANG': 'C'})


if __name__=="__main__":
    if sys.argv[1:2] == ["run"]:
        run_isolated(sys.argv[2:])
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=["install","rollback"])
    parser.add_argument("archive",type=Path)
    options=parser.parse_args()
    activate(options.archive,options.action)

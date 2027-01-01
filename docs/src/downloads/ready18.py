"""Verified Linux rc.18 session. Use python3 -I ready18.py --stream -- session --json."""
import hashlib
import os
from pathlib import Path
import sys

TARGETS={
    ("Linux","x86_64"):"x86_64-unknown-linux-gnu",
}
def require(ok,reason):
    if not ok: raise SystemExit(reason)

# Never silently fall back to direct execution or an older active release.
BINARIES = {
    'x86_64-unknown-linux-gnu': 'ce1285bad7e8ee89f3a6b24e6a1c52c3b0b4c1465b5b1348d8b9e42b6669cb65',
}


def run_isolated(args):
    """Only explicit regular file grants and bounded native runner options."""
    require(sys.flags.isolated, "Use python3 -I ready18.py [OPTIONS] -- COMMAND")
    key = TARGETS.get((sys.platform.capitalize(), os.uname().machine))
    require(key in BINARIES, "Unsupported platform.")
    root = Path.home()/".local/share/jmax-square-lab"
    target = Path("0.1.34-rc.18/jmax")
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
        require(args[i] in ('--input','--input-bytes','--output-bytes','--heap-bytes','--work','--depth','--address-bytes')
                and i+1 < len(args) and args[i+1] != '--', "Invalid isolated runner option.")
        i += 2
    require(i < len(args), "Separate permissions and command with --")
    # No host execution paths, inherited service credentials or automatic tool grants.
    os.execve(exe, [str(exe), '--isolate', *args], {'PATH': '', 'LANG': 'C'})


if __name__ == '__main__':
    run_isolated(sys.argv[1:])

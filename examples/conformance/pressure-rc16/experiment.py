"""Apply a two millisecond fair-scheduling slice to this Linux launcher only."""
import ctypes
import os


def interactive_slice():
    class Attr(ctypes.Structure):
        _fields_ = [('size',ctypes.c_uint32), ('policy',ctypes.c_uint32),
                    ('flags',ctypes.c_uint64), ('nice',ctypes.c_int32),
                    ('priority',ctypes.c_uint32), ('runtime',ctypes.c_uint64),
                    ('deadline',ctypes.c_uint64), ('period',ctypes.c_uint64),
                    ('umin',ctypes.c_uint32), ('umax',ctypes.c_uint32)]
    libc=ctypes.CDLL(None,use_errno=True)
    def read():
        a=Attr()
        if libc.sched_getattr(0,ctypes.byref(a),ctypes.sizeof(a),0):
            raise OSError(ctypes.get_errno(),'sched_getattr')
        return a
    a=read()
    if a.policy or a.priority or a.flags or a.size != ctypes.sizeof(a):
        raise RuntimeError('Requires ordinary fair scheduling')
    before=(a.policy,a.nice,a.priority,a.umin,a.umax,os.sched_getaffinity(0))
    a.runtime=2000000
    if libc.sched_setattr(0,ctypes.byref(a),0):
        raise OSError(ctypes.get_errno(),'sched_setattr')
    b=read()
    if (b.policy,b.nice,b.priority,b.umin,b.umax,os.sched_getaffinity(0))!=before or b.runtime!=2000000:
        raise RuntimeError('Scheduler did not preserve the requested settings')

"""Verified Linux rc.16 session. Use python3 -I ready.py --stream -- session --json."""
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
    'x86_64-unknown-linux-gnu': 'ded3076e0713c0060e2f94ec5af741cfc7a1d5f4c40f568d0c5df0f67c206384',
}


def run_isolated(args):
    """Only explicit regular file grants and bounded native runner options."""
    require(sys.flags.isolated, "Use python3 -I ready.py [OPTIONS] -- COMMAND")
    key = TARGETS.get((sys.platform.capitalize(), os.uname().machine))
    require(key in BINARIES, "Unsupported platform.")
    root = Path.home()/".local/share/jmax-linux-lab"
    target = Path("0.1.34-rc.16/jmax")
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
    interactive_slice()
    run_isolated(sys.argv[1:])

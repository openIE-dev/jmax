"""JMax rc.24 · optional Linux worker scheduling for --stream -- session --json."""
import hashlib, os, platform, sys
from pathlib import Path

TARGETS={
    ("Linux","x86_64"):"x86_64-unknown-linux-gnu",
}
def require(ok,reason):
    if not ok: raise SystemExit(reason)

BINARIES = {
    'x86_64-unknown-linux-gnu': 'b619d411b2e327363b935af25c8e1bb3feb81766519d52f3b5e7d9bf0a0aba17',
}


import ctypes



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
    try:
        a=read()
    except (AttributeError,OSError):
        return False
    if a.policy or a.priority or a.flags or a.size != ctypes.sizeof(a):
        return False
    before=(a.policy,a.nice,a.priority,a.umin,a.umax,os.sched_getaffinity(0))
    if not hasattr(libc,'sched_setattr') or a.runtime<=100_000:
        return False
    a.runtime=100_000
    if libc.sched_setattr(0,ctypes.byref(a),0):
        return False
    b=read()
    if (b.policy,b.nice,b.priority,b.umin,b.umax,os.sched_getaffinity(0))!=before:
        raise RuntimeError('Scheduler did not preserve the requested settings')
    return b.runtime==100_000


def run_isolated(args):
    """Only explicit regular file grants and bounded native runner options."""
    require(sys.flags.isolated, "Use python3 -I worker24.py run [OPTIONS] -- COMMAND")
    key = TARGETS.get((platform.system(), platform.machine()))
    require(key in BINARIES, "Unsupported platform.")
    root = Path.home()/".local/share/jmax-status-lab"
    target = Path("0.1.34-rc.24/jmax")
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
    if args[i+1:]==['session','--json'] and '--stream' in args[:i]:
        interactive_slice()
    os.execve(exe, [str(exe), '--isolate', *args], {'PATH': '', 'LANG': 'C'})


if __name__=="__main__":
    if sys.argv[1:2] == ["run"]:
        run_isolated(sys.argv[2:])
    else:
        raise SystemExit("Use python3 -I worker24.py run --stream -- session --json")

"""Launch signed JMax rc.16 on a shared Linux host."""
import sys, argparse, hashlib, io, os, platform, subprocess, tarfile, tempfile
from pathlib import Path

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
    require(sys.flags.isolated, "Use python3 -I install.py run [OPTIONS] -- COMMAND")
    key = TARGETS.get((platform.system(), platform.machine()))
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


"""Linux launch-time CPU queue sampling. No elevated priority or ongoing monitor."""
import os
from pathlib import Path
import time


def queues(text):
    lines = text.splitlines()
    if not lines or lines[0] not in ('version 15', 'version 16', 'version 17'):
        return {}
    result = {}
    for line in lines[1:]:
        if not line.startswith('cpu'):
            continue
        fields = line.split()
        if len(fields) != 10 or not fields[0][3:].isdigit():
            return {}
        core = int(fields[0][3:])
        if core in result or not fields[8].isdigit():
            return {}
        result[core] = int(fields[8])
    return result


def shortlist(allowed, snapshots):
    # Remove only persistently congested CPUs. A third of the mask is the
    # maximum to set aside. Leave room for migrations when other tasks move.
    if len(allowed) < 3 or len(snapshots) < 3:
        return allowed
    scores = {}
    for cpu in allowed:
        rates = []
        for (start, before), (end, after) in zip(snapshots, snapshots[1:]):
            if end <= start or cpu not in before or cpu not in after or after[cpu] < before[cpu]:
                return allowed
            rates.append((after[cpu] - before[cpu]) / (end - start))
        scores[cpu] = min(rates)
    cutoff = min(scores.values()) + 0.5
    high = [i for i in sorted(allowed, key=scores.get, reverse=True) if scores[i] > cutoff]
    return allowed.difference(high[:len(allowed)//3])


def avoid_queues():
    try:
        scope = os.sched_getaffinity(0)
        if len(scope) < 3:
            return
        samples = []
        for i in range(3):
            if i:
                time.sleep(.009)
            q = queues(Path('/proc/schedstat').read_text())
            if not q:
                return
            samples.append((time.monotonic_ns(), q))
        chosen = shortlist(scope, samples)
        if chosen != scope and os.sched_getaffinity(0) == scope:
            os.sched_setaffinity(0, chosen)
    except (OSError, ValueError, OverflowError, AttributeError):
        return


if __name__ == '__main__':
    args = sys.argv[1:]
    if args[:1] == ['--avoid-queues']:
        avoid_queues()
        args = args[1:]
    run_isolated(args)

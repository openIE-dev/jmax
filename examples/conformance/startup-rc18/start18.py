"""Verified Linux rc.18 session. Use python3 -I start18.py --stream -- session --json."""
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


import time
def read():
    data = {}
    for line in Path('/proc/stat').read_text().splitlines():
        words = line.split()
        if not words or not words[0].startswith('cpu') or not words[0][3:].isdigit():
            continue
        if len(words) < 9:
            raise ValueError('incomplete CPU counters')
        ticks = list(map(int, words[1:9]))
        data[int(words[0][3:])] = sum(ticks), ticks[3] + ticks[4]
    return data

def siblings(cpu):
    try:
        text = Path(f'/sys/devices/system/cpu/cpu{cpu}/topology/thread_siblings_list').read_text()
        group = set()
        for pair in text.strip().split(','):
            lo, *hi = map(int, pair.split('-'))
            group.update(range(lo, (hi or [lo])[0] + 1))
        return group | {cpu}
    except (OSError, ValueError):
        return {cpu}

def fraction(a, b):
    span, idle = b[0] - a[0], b[1] - a[1]
    if not 0 <= idle <= span or not span:
        return None
    return (span-idle)/span

def rank(allowed, samples, groups):
    # Prefer a physical core without a busy sibling. Penalize incomplete data.
    def cost(cpu):
        group = groups[cpu]
        load = [sum(s.get(i, 1.0) for i in group) for s in samples]
        return max(load), sum(load), sum(s[cpu] for s in samples), cpu
    eligible = {i for i in allowed if all(i in s for s in samples)}
    if not samples or not eligible:
        return None
    best = min(eligible, key=cost)
    # Let the OS schedule the process when all cores appear fully occupied.
    if all(s[best] == 1 for s in samples):
        return None
    return best

def choose():
    allowed = os.sched_getaffinity(0)
    if len(allowed) <= 1:
        return None, []
    samples = []
    try:
        delay = max(.015, 1.5/os.sysconf('SC_CLK_TCK'))
        if delay > .05:
            return None, []
        before = read()
        for _ in range(2):
            time.sleep(delay)
            after = read()
            samples.append({i: rate for i in before.keys() & after.keys()
                            if (rate := fraction(before[i],after[i])) is not None})
            before = after
    except (ValueError, OSError, ZeroDivisionError):
        return None, []
    allowed &= os.sched_getaffinity(0)
    return rank(allowed, samples, {i:siblings(i) for i in allowed}), samples

def start_on_preferred_cpu(verify):
    """Start on an idle core without confining a long-running session to it."""
    try:
        original = os.sched_getaffinity(0)
        cpu, _ = choose()
        # Do not overwrite a policy change observed during sampling.
        select = (len(original) > 1 and cpu in original and
                  os.sched_getaffinity(0) == original)
    except (OSError, ValueError, AttributeError):
        select = False
    if not select:
        verify()
        return None
    try:
        os.sched_setaffinity(0, {cpu})
    except OSError:
        verify()
        return None
    try:
        verify()
    finally:
        # Keep the initial placement but let Linux migrate the worker as
        # contention changes. Never launch an accidentally confined worker.
        require(os.sched_getaffinity(0) == {cpu}, "CPU policy changed during startup.")
        os.sched_setaffinity(0, original)
        require(os.sched_getaffinity(0) == original, "Could not restore the launch CPU set.")
    return cpu


def run_isolated(args):
    """Only explicit regular file grants and bounded native runner options."""
    require(sys.flags.isolated, "Use python3 -I start18.py [OPTIONS] -- COMMAND")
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
    def verify():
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
    if args[i+1:] == ['session','--json'] and '--stream' in args[:i]:
        start_on_preferred_cpu(verify)
    else:
        verify()
    os.execve(exe, [str(exe), '--isolate', *args], {'PATH': '', 'LANG': 'C'})


if __name__ == '__main__':
    run_isolated(sys.argv[1:])

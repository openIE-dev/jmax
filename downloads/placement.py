"""Optional Linux CPU selection for the isolated JMax 0.1.34-rc.15 launcher."""
import json
import os
from pathlib import Path
import sys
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

def main(args):
    if not sys.flags.isolated or not sys.platform.startswith('linux'):
        raise SystemExit('Use python3 -I placement.py [OPTIONS] -- COMMAND on Linux.')
    if not args or args == ['--help']:
        print('Use python3 -I placement.py [OPTIONS] -- COMMAND or --describe.')
        return
    start = time.monotonic_ns()
    cpu, windows = choose()
    if args == ['--describe']:
        print(json.dumps(dict(cpu=cpu, elapsed_ns=time.monotonic_ns()-start, windows=windows)))
        return
    if cpu is not None and cpu in os.sched_getaffinity(0):
        try:
            os.sched_setaffinity(0,{cpu})
        except OSError:
            pass  # Affinity is optional. Isolation and binary verification are mandatory.
    installer = Path(__file__).resolve().with_name('install.py')
    os.execv(sys.executable,[sys.executable,'-I',str(installer),'run',*args])

if __name__ == '__main__':
    main(sys.argv[1:])

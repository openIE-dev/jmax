"""Opt-in Linux launcher for a long, isolated single-project session."""
import os
from pathlib import Path
import sys
import time


def activity():
    readings = {}
    for line in Path('/proc/stat').read_text().splitlines():
        name, *parts = line.split()
        if name.startswith('cpu') and name[3:].isdigit():
            fields = list(map(int, parts[:8]))
            readings[int(name[3:])] = (sum(fields), fields[3]+fields[4])
    return readings


def siblings(cpu):
    path = Path(f'/sys/devices/system/cpu/cpu{cpu}/topology/thread_siblings_list')
    if not path.is_file():
        return {cpu}
    cores = set()
    for section in path.read_text().strip().split(','):
        first, *last = map(int, section.split('-'))
        cores.update(range(first, 1+(last or [first])[0]))
    return cores


def choose():
    allowed = os.sched_getaffinity(0)
    if len(allowed) == 1:
        return min(allowed)
    before = activity()
    time.sleep(1)
    after = activity()
    busy = {i: 1-(idle-before[i][1])/max(1,total-before[i][0])
            for i,(total,idle) in after.items() if i in before}

    def rank(i):
        return (sum(busy.get(n,1) for n in siblings(i)),busy.get(i,1),i)

    return min(allowed & os.sched_getaffinity(0), key=rank)


if __name__ == '__main__':
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_absolute():
        raise SystemExit('Usage: python3 launch.py /absolute/path/to/jmax')
    exe = Path(sys.argv[1]).resolve(strict=True)
    cpu = choose()
    os.sched_setaffinity(0, {cpu})
    print(f'JMax isolated session on CPU {cpu}', file=sys.stderr, flush=True)
    os.execve(exe, [str(exe),'--isolate','--heap-bytes','67108864','--depth','128',
                     '--output-bytes','4194304','--stream','--','session','--json'],
              {'RAYON_NUM_THREADS':'1','PATH':''})

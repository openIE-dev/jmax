"""Rank physical cores before a Linux job. Never use benchmark outcomes."""
from pathlib import Path
import json, os, sys, time

def read():
    result = {}
    for row in Path('/proc/stat').read_text().splitlines():
        name, *parts = row.split()
        if name.startswith('cpu') and name[3:].isdigit():
            ticks = list(map(int,parts[:8]))
            result[int(name[3:])] = (sum(ticks),ticks[3]+ticks[4])
    return result

def siblings(cpu):
    path = Path(f'/sys/devices/system/cpu/cpu{cpu}/topology/thread_siblings_list')
    members = set()
    for group in path.read_text().strip().split(','):
        lo,*hi = map(int,group.split('-'))
        members.update(range(lo, (hi or [lo])[0]+1))
    return members

def choose():
    allowed = os.sched_getaffinity(0)
    if len(allowed)==1:
        return min(allowed), []
    windows = []
    before = read()
    for _ in range(4):
        time.sleep(.25)
        after = read()
        windows.append({i:1-(idle-before[i][1])/max(1,total-before[i][0])
                        for i,(total,idle) in after.items() if i in before})
        before = after
    allowed &= os.sched_getaffinity(0)
    def rank(cpu):
        group = siblings(cpu)
        load = [sum(w.get(i,1) for i in group) for w in windows]
        return (max(load),sum(load),max(w.get(cpu,1) for w in windows),cpu)
    return min(allowed,key=rank), windows

if __name__=='__main__':
    cpu,windows = choose()
    if len(sys.argv)==1:
        Path('placement.json').write_text(json.dumps(dict(chosen=cpu,windows=windows,load=os.getloadavg()))+'\n')
        print(cpu)
    else:
        # Keep all explicit isolation, version and binary checks in the signed installer.
        installer = Path(__file__).resolve().with_name('install.py')
        os.sched_setaffinity(0,{cpu})
        os.execv(sys.executable,[sys.executable,'-I',str(installer),'run',*sys.argv[1:]])

"""Sample the available CPUs before a diagnostic run. Never select by JMax result."""
import json,os,time
from pathlib import Path
def sample():
    out={}
    for line in Path('/proc/stat').read_text().splitlines():
        name,*fields=line.split()
        if name.startswith('cpu') and name[3:].isdigit():
            v=list(map(int,fields[:8]))
            out[int(name[3:])]=(sum(v),v[3]+v[4])
    return out
a=sample()
time.sleep(1)
b=sample()
use={i:1-(idle-a[i][1])/max(1,total-a[i][0]) for i,(total,idle) in b.items() if i in a}
def rank(i):
    siblings=Path(f"/sys/devices/system/cpu/cpu{i}/topology/thread_siblings_list").read_text()
    others=set()
    for group in siblings.strip().split(','):
        first,*last=map(int,group.split('-'))
        others.update(range(first,1+(last or [first])[0]))
    return (sum(use.get(j,1) for j in others),use[i],i)
cpus=sorted(os.sched_getaffinity(0))
chosen=min(cpus,key=rank)
Path('placement.json').write_text(json.dumps(dict(cpus=cpus,busy=use,chosen=chosen,load=os.getloadavg()))+'\n')
print(chosen)

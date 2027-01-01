"""First answer and four successive windows under changing, continuous peer load."""
import json, math, os, select, subprocess as sp, sys, tempfile, time
from pathlib import Path
from statistics import median
sys.path.insert(0,str(Path('performance').resolve()))
from workloads import SPEC, edits, source, expected, fingerprint
from placement import siblings

clock=time.perf_counter_ns
python=[sys.executable,'-I']
archive=Path('linux.tar').resolve()
if not __debug__ or fingerprint(archive)!='9483dcce21d68843d591a211272c682e49a298f37d449ec40d16d7738232d7c4':
    raise ValueError('Check rc.15 archive and enable validation')
base=Path.cwd()
modes={'direct':['install.py','run'],'pinned':['placement.py'],'legacy':['placement14.py']}
scope=os.sched_getaffinity(0)
cores=[]
for i in sorted(scope):
    if not siblings(i).intersection(cores):
        cores.append(i)
    if len(cores)==4: break
assert len(cores)==4
records=[]
peers=[]
def load(start):
    for i,p in enumerate(peers):
        assert p.poll() is None
        os.sched_setaffinity(p.pid,{cores[(start+i)%4]})
def run(mode,task,r):
    program,*opts=modes[mode]
    cmd=[*python,base/program,*opts,'--stream','--','session','--json']
    load(r%4)
    time.sleep(.02)
    start=clock()
    proc=sp.Popen(cmd,cwd=home,env=env,stdin=sp.PIPE,stdout=sp.PIPE)
    samples=[]
    try:
        for phase in range(5):
            if phase: load((r+phase)%4)
            window=[]
            for k in edits(r):
                message=source('candidate',task,k)
                if samples or window:start=clock()
                proc.stdin.write(message)
                proc.stdin.flush()
                if not select.select([proc.stdout],[],[],20)[0]:raise TimeoutError(task)
                raw=proc.stdout.readline()
                ns=clock()-start
                if not raw:raise ValueError((mode,task,phase,k,proc.poll()))
                result=json.loads(raw)
                assert result['ok'] and not result['result']['truncated'],result
                value=result['result']['numeric']
                assert math.isclose(expected(task,k),value,**SPEC['tolerance'])
                window.append([k,value,ns])
            samples.append(window)
        affinity=sorted(os.sched_getaffinity(proc.pid))
        assert set(affinity)<=set(cores)
        proc.stdin.close()
        assert proc.wait(timeout=10)==0 and not proc.stdout.read()
    finally:
        if proc.poll() is None:proc.kill();proc.wait()
    return dict(mode=mode,task=task,round=r,affinity=affinity,samples=samples)
with tempfile.TemporaryDirectory() as home:
    env=dict(HOME=home,PATH='/usr/bin',LANG='C')
    sp.run([*python,base/'install.py','install',archive],cwd=home,env=env,check=True)
    binary=fingerprint(Path(home)/'.local/share/jmax-preview/jmax')
    try:
        os.sched_setaffinity(0,set(cores))
        for _ in range(2):
            peers.append(sp.Popen([*python,'-c','import time\nend=time.monotonic()+480\nwhile time.monotonic()<end: pass']))
        for r in range(SPEC['rounds']):
            for j,task in enumerate(SPEC['workloads']):
                names=list(modes)
                offset=(r+j)%len(names)
                for name in names[offset:]+names[:offset]:
                    records.append(run(name,task,r))
            print('round',r+1,len(records),'sessions',flush=True)
        assert all(p.poll() is None for p in peers)
    finally:
        for p in peers:p.terminate();p.wait()
        os.sched_setaffinity(0,scope)
Path('sessions.json').write_text(json.dumps(dict(binary=binary,cores=cores,records=records),separators=(',',':'))+'\n')
for task in SPEC['workloads']:
    for mode in modes:
        rows=[b['samples'] for b in records if b['mode']==mode and b['task']==task]
        print(task,mode,'first ms',round(median(a[0][0][2] for a in rows)/1e6,2),'window p95 us', [round(median(sorted(x[2] for x in a[i][4:])[19] for a in rows)/1000,1) for i in range(5)])

"""First answer and nine successive windows under changing, continuous peer load."""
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
import shutil
base=Path.cwd()
short='--short' in sys.argv[1:]
candidate=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else None
if candidate:
    digest=fingerprint(candidate)
    orig=Path("interactive.py").read_text()
    assert orig.count("c0d598f562843a623c87ded09eee45a6903c6539648fbf5d462e8e7dc92fca5a")==1
    if short:
        orig=Path('slice.py').read_text()+'\n'+orig.replace('    run_isolated(args)','    interactive_slice()\n    run_isolated(args)')
    Path('candidate.py').write_text(orig.replace("c0d598f562843a623c87ded09eee45a6903c6539648fbf5d462e8e7dc92fca5a",digest)
                                 .replace("0.1.34-rc.15","0.1.34-rc.16").replace(".local/share/jmax-preview",".local/share/jmax-experiment"))
modes={'direct':['install.py','run'],'pinned':['placement.py'],'shared':['candidate.py' if candidate else 'interactive.py']}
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
def snapshot(pid):
    proc=Path('/proc')
    pending=[pid]
    usage={}
    while pending:
        process=pending.pop()
        tasks=proc/str(process)/'task'
        for thread in tasks.iterdir():
            pending.extend(map(int,(thread/'children').read_text().split()))
            usage[int(thread.name)]=tuple(map(int,(thread/'schedstat').read_text().split()[:3]))
    client=proc/'thread-self'/'schedstat'
    usage[0]=tuple(map(int,client.read_text().split()[:3]))
    return usage

def delta(before,after):
    return {name:[sum(after[k][j]-before[k][j] for k in before.keys() & after.keys() if bool(k)==worker) for j in range(3)]
            for name,worker in [('engine',True),('client',False)]}

def run(mode,task,r):
    program,*opts=modes[mode]
    cmd=[*python,base/program,*opts,'--stream','--','session','--json']
    load(r%4)
    time.sleep(.02)
    start=clock()
    proc=sp.Popen(cmd,cwd=home,env=env,stdin=sp.PIPE,stdout=sp.PIPE)
    samples=[]; accounting=[]
    try:
        for phase in range(9):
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
                if len(window)==4: mark=snapshot(proc.pid)
            accounting.append(delta(mark,snapshot(proc.pid)))
            samples.append(window)
        affinity=sorted(os.sched_getaffinity(proc.pid))
        assert set(affinity)<=set(cores)
        proc.stdin.close()
        assert proc.wait(timeout=10)==0 and not proc.stdout.read()
    finally:
        if proc.poll() is None:proc.kill();proc.wait()
    return dict(mode=mode,task=task,round=r,affinity=affinity,samples=samples,accounting=accounting)
with tempfile.TemporaryDirectory() as home:
    env=dict(HOME=home,PATH='/usr/bin',LANG='C')
    sp.run([*python,base/'install.py','install',archive],cwd=home,env=env,check=True)
    if candidate:
        prefix=Path(home)/'.local/share/jmax-experiment'
        exe=prefix/'0.1.34-rc.16/jmax'
        exe.parent.mkdir(parents=True)
        shutil.copy(candidate,exe)
        for node in (prefix,exe.parent,exe):node.chmod(0o700)
        (prefix/'jmax').symlink_to(exe.relative_to(prefix))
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
Path('shared.json').write_text(json.dumps(dict(binary=binary,short=short,candidate=digest if candidate else binary,cores=cores,records=records),separators=(',',':'))+'\n')
for task in SPEC['workloads']:
    for mode in modes:
        rows=[b['samples'] for b in records if b['mode']==mode and b['task']==task]
        print(task,mode,'first ms',round(median(a[0][0][2] for a in rows)/1e6,2),'window p95 us', [round(median(sorted(x[2] for x in a[i][4:])[19] for a in rows)/1000,1) for i in range(9)])

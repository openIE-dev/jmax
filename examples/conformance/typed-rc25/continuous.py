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
study=sys.argv[1]
assert study in ('original','fresh','confirm')
from vectors import vector
candidate=Path('jmax').resolve()
digest=fingerprint(candidate)
if digest!='36df12f1874e5e91530a69dc3c80519bf16f6735ede8d20a8896409385c4b2d6': raise ValueError('Wrong candidate')
modes={'direct':['install.py','run'],'pinned':['placement.py'],'shared':['worker25.py','run'],'plain':['plain25.py','run']}
scope=os.sched_getaffinity(0)
cores=[]
for i in sorted(scope):
    if not siblings(i).intersection(cores):
        cores.append(i)
    if len(cores)==4: break
assert len(cores)==4
records=[]
peers=[]
fixed=[]
pressure=int(sys.argv[2])
assert pressure in (0,2)
def counters():
    return Path('/proc/pressure/cpu').read_text().splitlines()[0]
def scheduler(pid):
    status={}
    pending=[pid]
    while pending:
        parent=pending.pop()
        for task in (Path('/proc')/str(parent)/'task').iterdir():
            pending.extend(map(int,(task/'children').read_text().split()))
            fields=dict(x.strip().split(':',1) for x in (task/'sched').read_text().splitlines()
                        if ':' in x)
            data={k.strip():v.strip() for k,v in fields.items()}
            key=(task/'comm').read_text().strip()
            status.setdefault(key,[]).append([int(data['se.slice']),int(data['prio']),int(data['policy'])])
    return status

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

assert fingerprint(base/'worker25.py')=='4885b453a5a8fec008fa0a30de478ef6c520981796d86bdf545477897fad3ff0'
assert fingerprint(base/'plain25.py')=='55a86b0ea4d3104f5b43cda8fcea653e14bf99dd7ed14843d11157d3b34c7590'

def run(mode,task,r):
    return session(mode,task,r)

def session(mode,task,r):
    program,*opts=modes[mode]
    cmd=[*python,base/program,*opts,'--stream','--','session','--json']
    load(r%4)
    time.sleep(.02)
    start=clock()
    allowed=sorted(os.sched_getaffinity(0))
    def caller():
        fields=dict(x.strip().split(':',1) for x in Path('/proc/thread-self/sched').read_text().splitlines() if ':' in x)
        return [int(next(v for k,v in fields.items() if k.strip()==key)) for key in ('se.slice','prio','policy')]
    before=caller()
    row=measure(mode,task,r,start,cmd)
    row['caller']=[before,caller()]
    assert sorted(os.sched_getaffinity(0))==cores
    return dict(row,chosen=None,client=allowed,restored=cores)

def measure(mode,task,r,start,cmd):
    proc=sp.Popen(cmd,cwd=home,env=env,stdin=sp.PIPE,stdout=sp.PIPE)
    samples=[]; accounting=[]
    try:
        for phase in range(9):
            if phase: load((r+phase)%4)
            window=[]
            for k in vector(study,task,r,phase):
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
        sched=scheduler(proc.pid)
        proc.stdin.close()
        assert proc.wait(timeout=10)==0 and not proc.stdout.read()
    finally:
        if proc.poll() is None:proc.kill();proc.wait()
    return dict(mode=mode,task=task,round=r,affinity=affinity,scheduler=sched,samples=samples,accounting=accounting)
with tempfile.TemporaryDirectory() as home:
    env=dict(HOME=home,PATH='/usr/bin',LANG='C')
    sp.run([*python,base/'install.py','install',archive],cwd=home,env=env,check=True)
    if candidate:
        prefix=Path(home)/'.local/share/jmax-typed-lab'
        exe=prefix/'0.1.34-rc.25/jmax'
        exe.parent.mkdir(parents=True)
        shutil.copy(candidate,exe)
        for node in (prefix,exe.parent,exe):node.chmod(0o700)
        (prefix/'jmax').symlink_to(exe.relative_to(prefix))
    binary=fingerprint(Path(home)/'.local/share/jmax-preview/jmax')
    try:
        os.sched_setaffinity(0,set(cores))
        for _ in range(2):
            peers.append(sp.Popen([*python,'-c','import time\nend=time.monotonic()+3600\nwhile time.monotonic()<end: pass']))
        start_load=counters()
        for cpu in cores:
            for _ in range(pressure):
                p=sp.Popen([*python,'-c','import time\nend=time.monotonic()+3600\nwhile time.monotonic()<end: pass'])
                fixed.append(p)
                os.sched_setaffinity(p.pid,{cpu})
        for r in range(3*SPEC['rounds']):
            for j,task in enumerate(SPEC['workloads']):
                names=list(modes)
                offset=(r+j)%len(names)
                for name in names[offset:]+names[:offset]:
                    records.append(run(name,task,r))
            print('round',r+1,len(records),'sessions',flush=True)
        end_load=counters()
        assert all(p.poll() is None for p in peers+fixed)
        assert all(os.sched_getaffinity(p.pid)=={cores[i//pressure]} for i,p in enumerate(fixed))
    finally:
        for p in peers+fixed:p.terminate();p.wait()
        os.sched_setaffinity(0,scope)
for epoch in range(3):
    block=records[epoch*176:(epoch+1)*176]
    assert len(block)==176
    Path(f'{study}{epoch}.json').write_text(json.dumps(dict(binary=binary, study=study, policy='continuous',
        cycle=epoch, fixed=pressure, load=[start_load,end_load], candidate=digest, cores=cores, records=block),separators=(',',':'))+'\n')

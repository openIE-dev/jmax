"""Measure the verified installer's first isolated response including CPU selection."""
from pathlib import Path
import hashlib, json, os, subprocess, sys, tempfile, time
from statistics import median
from placement import siblings

if not __debug__:raise RuntimeError("Assertions required")
here=Path(__file__).resolve().parent
archive=Path(sys.argv[1]).resolve()
app=here/'install.py'
cmd=[sys.executable,'-I']
device=os.sched_getaffinity(0)
study=dict(archive=hashlib.sha256(archive.read_bytes()).hexdigest(),available=sorted(device))
with tempfile.TemporaryDirectory() as h:
    env=dict(HOME=h,LANG='C',PATH='/usr/bin')
    def run(*args):
        return subprocess.run([*cmd,*args],env=env,cwd=h,timeout=12,input=b'',capture_output=True)
    assert run(app,'install',archive).returncode==0
    launcher=here/'placement.py'
    original=here/'placement14.py'
    variants={'direct':[app,'run'],'old':[original],'new':[launcher]}
    assert run(launcher,'--','eval','6*7').stdout.strip()==b'I64(42)'
    assert run(launcher,'--work','1','--','eval','6*7').returncode!=0
    assert run(launcher,'--','run','missing.jm').returncode!=0
    allowed=sorted(device)
    cpu=8 if 8 in device else allowed[0]
    second=next(c for c in allowed if c not in siblings(cpu))
    for phase in ('normal','competition'):
        records=[]
        peer=None
        try:
            if phase=='competition':
                os.sched_setaffinity(0,{cpu})
                peer=subprocess.Popen([*cmd,'-c','import time\nend=time.monotonic()+90\nwhile time.monotonic()<end: pass'])
                os.sched_setaffinity(0,{cpu,second})
            scope=os.sched_getaffinity(0)
            for i in range(11):
                row={}
                keys=list(variants)
                for k in keys[i%3:]+keys[:i%3]:
                    start=time.monotonic_ns()
                    reply=run(*variants[k],'--','eval','6*7')
                    row[k]=time.monotonic_ns()-start
                    assert reply.returncode==0 and reply.stdout.strip()==b'I64(42)',reply.stderr[:120]
                desc=json.loads(run(launcher,'--describe').stdout)
                assert desc['cpu'] is None or desc['cpu'] in scope
                row.update(chosen=desc['cpu'],selection_ns=desc['elapsed_ns'])
                records.append(row)
            if peer is not None: assert peer.poll() is None
            study[phase]=dict(affinity=sorted(scope),peer=cpu if peer else None,rows=records)
            print(phase,{k:round(median(r[k] for r in records)/1e6,2) for k in [*variants,'selection_ns']},flush=True)
        finally:
            os.sched_setaffinity(0,device)
            if peer:
                peer.terminate()
                peer.wait()
    installed=Path(h)/'.local/share/jmax-preview/jmax'
    study['binary']=hashlib.sha256(installed.read_bytes()).hexdigest()
    installed.resolve().write_bytes(b'changed')
    reply=run(launcher,'--','eval','6*7')
    assert reply.returncode and b'changed' in reply.stderr and not reply.stdout
    study['rejected']=['work','missing','changed']
Path('launch.json').write_text(json.dumps(study,indent=1)+'\n')
print('PASS launch')

"""Replay deterministic limit boundaries in a single thread. Use only synthetic operands."""
from pathlib import Path
import hashlib,json,os,subprocess,sys,tempfile
exe=Path(sys.argv[1]).resolve()
if not __debug__ or subprocess.check_output([exe,'--version']).strip()!=b'jmax 0.1.34-rc.11':
    raise ValueError("expected rc.11 and assertions")
def call(*args,env=None,stdin=b''):
    p=subprocess.run([exe,*args],env=env,input=stdin,timeout=30,capture_output=True)
    assert b'PRIVATE_SAMPLE' not in p.stdout+p.stderr
    return p
def isolated(args,flags=(),data=b''):
    return call('--isolate',*flags,'--',*args,stdin=data)
def reject(p,reason):
    assert p.returncode==2 and not p.stdout and reason in p.stderr,(p.returncode,p.stderr[:140])
def threshold(args,kind,upper):
    reason,exitcode={'WORK':(b'work budget',78),'DEPTH':(b'depth budget',79)}[kind]
    def run(n):
        e=dict(os.environ,RAYON_NUM_THREADS="1")
        e['JMAX_'+kind+'_LIMIT']=str(n)
        p=call(*args,env=e)
        if p.returncode==0: return True
        assert p.returncode==exitcode and reason in p.stderr,(args,kind,n,p.returncode,p.stderr[:100])
        return False
    lo,hi=0,upper
    assert run(hi)
    while hi-lo>1:
        mid=(lo+hi)//2
        if run(mid):hi=mid
        else:lo=mid
    assert lo>1
    for _ in range(3):
        assert not run(lo) and run(hi)
    flags=['--'+kind.lower(),str(lo)]
    if args[0]=="run":flags+=['--input','work.jm']
    reject(isolated(args,flags),reason)
    flags[1]=str(hi)
    assert isolated(args,flags).returncode==0
    return hi
with tempfile.TemporaryDirectory() as d:
    os.chdir(d)
    Path('work.jm').write_text('sum(k*2.0 for k in 1..=1000)\n')
    result={}
    for args in (['eval','6*7'],['run','work.jm'],['eval','sum(k*2.0 for k in 1..=10000)']):
        result[' '.join(args)]={k:threshold(args,k,n) for k,n in [('WORK',1000000),('DEPTH',256)]}
    for key,max_n in [('--work',64000000000),('--depth',256),('--output-bytes',8388608)]:
        for n in ('0','-1','x',str(max_n+1)):
            reject(isolated(['eval','6*7'],[key,n]),b'invalid execution limit')
        reject(isolated(['eval','6*7'],[key,'1',key,'2']),b'duplicate')
    for data in (b'{"session\\u0049d":"PRIVATE_SAMPLE","session\\u0049d":"ok"}\n',
                 b'{"source":"sessionId\\u003dPRIVATE_SAMPLE"}\n'):
        for opt in ([],['--stream']):
            reject(isolated(['session','--json'],opt,data),b'sensitive')
        Path('input.json').write_bytes(data)
        reject(isolated(['eval','6*7'],['--input','input.json']),b'sensitive')
    frame=b'{"op":"append","source":"6*7"}\n'
    for args,data in [(['session','--json'],frame),(['mcp'],b'{"id":1,"method":"ping"}\n'),([],b'6*7\n')]:
        valid=isolated(args,['--stream'],data)
        assert valid.returncode==0 and valid.stdout,(args,valid.stderr)
        reject(isolated(args,['--stream','--output-bytes','1'],data),b'output budget')
    n=len(isolated(['eval','6*7']).stdout)
    reject(isolated(['eval','6*7'],['--output-bytes',str(n-1)]),b'output budget')
    assert isolated(['eval','6*7'],['--output-bytes',str(n)]).stdout.strip()==b'I64(42)'
print(json.dumps(dict(binary=hashlib.sha256(exe.read_bytes()).hexdigest(),thresholds=result,
    repeats=3,invalid_options=15,escaped=6,streams=3,output_boundary=n),indent=2))

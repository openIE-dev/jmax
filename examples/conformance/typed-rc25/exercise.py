"""Bound real CLI work in disposable projects with deterministic, synthetic files."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json, os, re, shutil, subprocess, sys, tempfile
from inputs import create

here=Path(__file__).resolve().parent
exe=Path(sys.argv[1]).resolve()
mode=sys.argv[2]
pinned=sha256(exe.read_bytes()).hexdigest()
if pinned!=sys.argv[3]:raise ValueError('unexpected build')
isolated=mode.startswith('isolated')
cases=json.loads((here/'entry_cases.json').read_text())
assert __debug__ and len(cases)==100
cases.update({
    'bench':'bench --max-n 8'.split(), 'energy':'energy --max-n 16'.split(),
    'lbm':'lbm --case cavity --nx 16 --ny 16 --steps 10 --re 100 --plot cavity.svg'.split(),
    'mcp':['mcp'], 'session':['session','--json'],
    'heat':'heat --nx 12 --ny 10 --left 100 --right 0'.split(),
    'modal':'modal --nx 8 --ny 4 --modes 3 --show 1 --out mode.svg'.split(),
    'inverse-design':'inverse-design --n 10 --inclusion 2 --excitations 4 --iters 5 --out recovered.svg'.split(),
    'topopt':'topopt --nx 12 --ny 8 --volfrac 0.4 --iters 3 --out topology.svg'.split(),
    'stress':'stress --nx 12 --ny 6 --load 1000 --out stress.svg'.split(),
    'stokes':'stokes --n 8 --out cavity.svg'.split(),
    'sde':['sde','0.05*y','0.2*y','--y0','1','--t1','1','--paths','48','--plot','path.svg'],
})
if not isolated:
    cases['splom'] += ['--pkg',str(here/'pkg')]
messages={'repl':b'6*7\n','session':b'{"op":"replace","source":"6*7"}\n','mcp':b'{"id":1,"method":"ping"}\n'}
envkeys={'work':'JMAX_WORK_LIMIT','depth':'JMAX_DEPTH_LIMIT','heap-bytes':'JMAX_HEAP_BYTES'}
limits={'work':64_000_000_000,'depth':256,'heap-bytes':2**30}
codes={'work':78,'depth':79,'heap-bytes':80}

def seed(root):
    create(root)
    for f in ['study.jmnb','input-719.json','receiver.json','deployment.json','ridge.json',
              'glm-example.json','lm-example.json','power.csv','power.schema.json']:
        shutil.copyfile(here/f,root/f)
    for name,body in {
        'a':'1 2 3 4 5 6 7 8','b':'2 3 4 6 7 8 9 11','m':'2 1\n1 3','rhs':'5 10',
        'x':'0 1\n1 2\n2 3\n3 6\n4 5', 'y':'0 2\n1 4\n2 6\n3 8\n4 10',
        't':'\n'.join(f'{i} {i*i} {i%4}' for i in range(1,35)),
        'lin':'{"op":"eigh","a":[[2,1],[1,3]]}', 'lp.txt':'3 2\n1 1 4\n1 0 2\n0 1 3',
        'qp.txt':'G\n2 0\n0 2\na\n0 0\nC\n1 1\nd\n2','selected.csv':'seq,station,power\n1,"""001""",8.3\n2,"""002""",8.7',
        'kernel.jmax':'fn main() -> float:\n  6.0 * 7.0','hello.jmax':'fn main() -> float:\n  2.0 + 3.0',
        'calibration.jm':'let x=2+3\nx*2',
        'signal.jmax':'fn main():\n  let xs = linspace(0.0, 10.0, 100)\n  let ys = [sin(x) * exp(-0.1 * x) for x in xs]\n  plot line xs, ys, title="damped sine"',
        'filter.s2p':'# GHz S RI R 50\n1 0.1 0 0.8 0 0.01 0 0.2 0\n2 0.05 0 0.9 0 0.02 0 0.1 0',
    }.items():
        (root/name).write_text(body+'\n')
    (root/'selected.schema.json').write_text(json.dumps(dict(fields=[
        dict(name=n,type=t,nullable=False) for n,t in
        [('seq','int64'),('station','utf8'),('power','float64')]])))
    def generate(args):
        return subprocess.run([exe,*args],env=clean(root),cwd=root,capture_output=True,timeout=30,check=True)
    generate(cases['emit'])
    (root/'integral.json').write_bytes(generate(['eval','--digits','80',cases['replay-integral'][-1]]).stdout)


def clean(d):
    return dict(HOME=str(d),PATH='',TMPDIR=str(d),NO_COLOR='1',LANG='C',RAYON_NUM_THREADS='1')


def exercise(name):
    args=cases[name]
    files=[x for x in args if x in available and not (name=='query' and x=='selected.csv')]
    # Emit creates model.onnx. Only ingest should read the prebuilt copy.
    if name=='emit':files.remove('model.onnx')
    if name=='query':files.append('power.schema.json')
    if name=='transcode':files.append('selected.schema.json')
    payload=messages.get(name,b'')
    def run(bounds,grants=files):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            for f in files:
                shutil.copyfile(fixtures/f,root/f)
            env=clean(root)
            lean=Path(os.environ.get('JMAX_STUDY_LEAN','/nonexistent'))
            if name=='verify':
                assert (lean/'bin/lean').is_file(), 'provide Lean 4.36.0'
                env['PATH']=str(lean/'bin')
                env['LEAN_NUM_THREADS']='1'
            if isolated:
                flags=[i for k,v in bounds.items() for i in ('--'+k,str(v))]
                argv=[exe,'--isolate',*flags,*(['--lean-root',str(lean)] if name=='verify' else []),*[i for f in grants for i in ('--input',f)],'--',*args]
            else:
                argv=[exe,*args]
                env.update({envkeys[k]:str(v) for k,v in bounds.items()})
            return subprocess.run(argv,env=env,cwd=root,capture_output=True,input=payload,timeout=35)
    original=run({})
    body=original.stdout+original.stderr
    if original.returncode!=0 or not body.strip() or re.search(rb'(?im)^\s*(?:error:|compile error|panic|failed:)',body):
        return dict(error=body[:230].decode(errors='replace'),exit=original.returncode)
    if name=='verify':
        assert b'Lean "verified"' in body
    if name=='mcp':
        assert json.loads(original.stdout)['result']=={}
    if name=='session':
        assert json.loads(original.stdout)['result']['numeric']==42
    data=dict(files=files,stdin=len(payload),exit=0,bytes=len(body))
    if 'probe' in mode:
        return data
    if isolated and files:
        denied=run({},[])
        assert denied.returncode and not denied.stdout,(name,'missing grant')
        data['withheld']=True
    def check(bounds,k):
        p=run(bounds)
        if p.returncode==0:
            assert (p.stdout+p.stderr).strip(),(name,'empty')
            return True
        if isolated:
            assert p.returncode==2 and not p.stdout and k.split('-')[0].encode()+b' budget' in p.stderr,(name,k,p.returncode,p.stderr[:100])
        else:
            assert p.returncode==codes[k] and b'budget exceeded' in p.stderr,(name,k,p.returncode,p.stderr[:100])
        return False
    exact={}
    for k in envkeys:
        low,high=0,limits[k]
        while low+1<high:
            mid=(low+high)//2
            if check({k:mid},k): high=mid
            else: low=mid
        exact[k]=high
    for n in range(2):
        for k,v in exact.items():
            assert v>1 and not check(exact|{k:v-1},k),(name,k,'expected rejection',exact)
        assert check(exact,'success'),(name,'recovery',exact)
    data['minima']=exact
    return data


def collect(name):
    try:
        return name,exercise(name)
    except (AssertionError,subprocess.TimeoutExpired) as e:
        return name,dict(error=str(e)[:350])


with tempfile.TemporaryDirectory() as d:
    fixtures=Path(d)
    seed(fixtures)
    available={p.name for p in fixtures.iterdir()}
    with ThreadPoolExecutor(2) as pool:
        rows={}
        for name,result in pool.map(collect,cases):
            rows[name]=result
            if 'error' in result:print(name,result,flush=True)
            if len(rows)%10==0:print('completed',len(rows),flush=True)
    assert sha256(exe.read_bytes()).hexdigest()==pinned
    Path(mode+'.json').write_text(json.dumps(dict(sha256=sha256(exe.read_bytes()).hexdigest(),
        cases=rows),indent=2)+'\n')
    print('Successful cases',sum('error' not in r for r in rows.values()))
    if any('error' in r for r in rows.values()):sys.exit(1)

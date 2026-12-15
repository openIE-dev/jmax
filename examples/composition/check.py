"""Validate and profile all dispatch cases on a fresh copy of the example."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
TOOL, ENGINE = (Path(v).resolve() for v in sys.argv[1:3])
CATALOG = HERE / 'catalog'
POLICY = CATALOG / 'trust.json'
if not __debug__:
    raise RuntimeError("Run with Python assertions enabled")

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def call(*args, reject=None):
    p = subprocess.run([TOOL, *args], capture_output=True, text=True, timeout=60)
    if reject:
        assert p.returncode and reject in p.stderr, (args, p.stdout, p.stderr)
        print("REJECT", args[0], reject, flush=True)
    else:
        assert p.returncode == 0, (args, p.stdout, p.stderr)
    return p.stdout.strip()

def run(base, export):
    export.mkdir()
    root = base / 'plant'
    shutil.copytree(HERE/'plant', root, ignore=shutil.ignore_patterns('.jmax', '*.lock'))
    main = root/'main.jm'
    args = root, POLICY, ENGINE
    def lock():
        call("lock",root,CATALOG/'registry',POLICY,ENGINE)
    for name in ('dual','grid'):
        payload = json.loads((CATALOG/'registry'/(name+'@1.0.0.jmx')).read_bytes())['payload']
        src = HERE/'sources'/name
        assert payload['source'] == (src/'lib.jm').read_text()
        assert payload['manifest'] == json.loads((src/'JMax.json').read_bytes())
    initial = main.read_text()
    for key in ('dd','df','fd'):
        for field in ('slope','value'):
            case = key+'_'+field
            source = initial.replace('delivered.slope','delivered.'+field)
            if key == 'df':
                source = source.replace('dual__Dual(0.9375, -0.001953125)', '0.9375')
            if key == 'fd':
                source = source.replace('dual__Dual(320.0, 2.0)', '320.0')
            main.write_bytes(source.encode())
            lock()
            assembled = export/(case+'.jm')
            fingerprint = call('source',*args,assembled)
            assert sha(assembled) == fingerprint == call('verify',*args).split()[-1]
            actual = float(call('run', *args))
            report = json.loads(call('profile', *args))
            assert report['schema'] == 'jmax.profile.v1' and report['source_sha256'] == fingerprint
            assert report['stable'] and len(report['warm']) == 31
            expected = 295.0 if field == 'value' else {'dd':1.0,'df':1.625,'fd':-0.875}[key]
            assert actual == report['scalar'] == expected, report
            functions = {f['symbol']:f for f in report['functions']}
            symbol, = functions['main']['calls']
            assert symbol.startswith('grid__net$')
            assert functions[symbol]['parameters'] == ['dual__Dual' if s=='d' else 'f64' for s in key]
            for r in [report['compile'], report['first'], *report['warm']]:
                assert r['allocations'] > 0 and r['bytes'] >= r['allocations'] and r['ns'] > 0
            (export/(case+'.json')).write_text(json.dumps(report, indent=2)+'\n')
            print("PASS",case,symbol,actual,fingerprint,flush=True)
            if case=='dd_slope':
                shutil.copyfile(root/'JMax.lock', export/'JMax.lock')
                call('source',*args,assembled,reject='destination already exists')
                assert sha(assembled) == fingerprint
                revoked = base/'denied.json'
                policy = json.loads(POLICY.read_bytes())
                policy['revoked_packages'] = ['dual@1.0.0']
                revoked.write_text(json.dumps(policy))
                for verb,extra in [('profile',[]),('source',[base/'blocked.jm'])]:
                    call(verb,root,revoked,ENGINE,*extra,reject='revoked package')
                assert not (base/'blocked.jm').exists()
    for expr,message in [('grid__net(1.0, 2.0)', 'No matching method'),
                         ('grid__choice(dual__Dual(1.0, 2.0), dual__Dual(2.0, 1.0))','Ambiguous method')]:
        main.write_bytes(('fn main() -> float:\n  '+expr+'\n').encode())
        lock()
        for verb in ('profile','run'):
            call(verb,*args,reject=message)
    main.write_bytes(initial.encode())
    call('profile',*args,reject='project changed')
    lock()
    assert float(call('run',*args))==1
    print('PASS two signed packages, exact dispatch, both rejections, recovery')

if __name__ == '__main__':
    print('COMPANION',call('--version'),sha(TOOL))
    print('ENGINE',subprocess.check_output([ENGINE,'--version'],text=True).strip(),sha(ENGINE))
    with tempfile.TemporaryDirectory() as folder:
        base = Path(folder)
        run(base, Path(sys.argv[3]) if len(sys.argv)>3 else base/'reports')

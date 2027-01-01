"""Exercise the Windows resource controls and explicitly unavailable isolation."""
from pathlib import Path
import hashlib, json, os, subprocess, sys, tempfile

exe = Path(sys.argv[1]).resolve()
digest = hashlib.sha256(exe.read_bytes()).hexdigest()
if os.name != 'nt' or digest != sys.argv[2] or not __debug__:
    raise ValueError('Use a pinned Windows build with checks enabled')
commands = json.loads(Path('entry_cases.json').read_bytes())
assert len(commands) == 100
results = {}
with tempfile.TemporaryDirectory() as tmp:
    env = {k:v for k,v in os.environ.items() if k.upper() in ('SYSTEMROOT','WINDIR')}
    env.update(USERPROFILE=tmp, TEMP=tmp, TMP=tmp, PATH='', HOME=tmp)
    def run(args, extra):
        return subprocess.run([exe,*args], env=env|extra, capture_output=True,
                              input=b'', cwd=tmp, timeout=30)
    for filename in ('calibration.jm','study.jm'):
        Path(tmp,filename).write_text('let x=2+3\nx*2\n')
    for name, args in commands.items():
        row = {}
        for key, code in [('WORK_LIMIT',78),('DEPTH_LIMIT',79),('HEAP_BYTES',80)]:
            p = run(args, {'JMAX_'+key:'1'})
            row[key] = p.returncode
            assert p.returncode == code and not p.stdout and b'budget exceeded' in p.stderr, (name,key,p.returncode,p.stderr[:100])
        results[name] = row
    denied = run(['--isolate','--','eval','6*7'],{})
    assert denied.returncode == 2 and not denied.stdout and b'isolated jobs unavailable' in denied.stderr
    clean = run(['eval','6*7'],{})
    assert clean.returncode == 0 and clean.stdout.strip() == b'I64(42)'
assert hashlib.sha256(exe.read_bytes()).hexdigest() == digest
data = dict(binary=digest,denied=denied.returncode,recovered=42,cases=results)
Path('windows-limits.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())
assert all(list(row.values()) == [78,79,80] for row in results.values())
print('PASS 300 Windows refusals, unavailable isolation and clean process')

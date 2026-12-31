"""Re-use the released test drivers with just the exact expected version updated."""
from pathlib import Path
import hashlib, json, os, subprocess, sys, tempfile

previous = Path(__file__).resolve().parent.parent/'release-rc13'
exe = Path(sys.argv[1]).resolve()
out = Path(sys.argv[2]).resolve()
out.mkdir(exist_ok=True)
if not __debug__ or subprocess.check_output([exe, '--version']).strip() != b'jmax 0.1.34-rc.14':
    raise ValueError('Use preview 14 and enable assertions')
digest = hashlib.sha256(exe.read_bytes()).hexdigest()
names = 'entry boundaries job privacy payload protocol meter fields fragments stream_grants device_limits'.split()
with tempfile.TemporaryDirectory() as d:
    root = Path(d)
    for data in ('surface.json','entry_cases.json'):
        (root/data).write_bytes((previous/data).read_bytes())
    for name in names:
        p = root/(name+'.py')
        p.write_text((previous/p.name).read_text().replace('rc.13','rc.14'))
        r = subprocess.run([sys.executable,'-B',p,exe,root/'surface.json'],cwd=root,
                           timeout=600,check=True,stdout=subprocess.PIPE)
        obj = json.loads(r.stdout)
        if obj.get('binary',digest)!=digest:
            raise ValueError(name)
        (out/(name+'.json')).write_bytes(r.stdout)
        print('PASS',name,flush=True)

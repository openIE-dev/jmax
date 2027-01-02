"""Synthetic private home. Test the same installer customers receive."""
from pathlib import Path
import json, os, subprocess, sys, tempfile
here=Path.cwd()
installer=here/'install.py'
cases=json.loads((here/'entry_cases.json').read_text())
assert len(cases)==100 and __debug__
with tempfile.TemporaryDirectory() as d:
    home=Path(d)
    env={'HOME':d,'PATH':'','LANG':'C','RAYON_NUM_THREADS':'999'}
    def invoke(*args,stdin=b''):
        p=subprocess.run([sys.executable,'-I',installer,*args],input=stdin,capture_output=True,
                         env=env,timeout=20,cwd=home)
        assert b'PRIVATE_MARKER' not in p.stdout+p.stderr
        return p
    def denied(*args):
        p=invoke('run',*args)
        assert p.returncode!=0 and not p.stdout, (args[:1],p.returncode)
        return p.stderr
    denied('--','eval','6*7')
    assert invoke('install',Path(sys.argv[1]).resolve()).returncode==0
    def address(*opts,stream=False):
        args=['--address-bytes',*opts]
        if stream: return invoke('run',*args,'--stream','--','session','--json',stdin=b'{"op":"replace","source":"6*7"}\n')
        return invoke('run',*args,'--','eval','6*7')
    for invalid in ('0','67108863','2147483649','nan','-1'):
        assert b'invalid address limit' in denied('--address-bytes',invalid,'--','eval','6*7')
    assert b'duplicate address limit' in denied('--address-bytes','67108864','--address-bytes','67108864','--','eval','6*7')
    for bound in ('67108864','2147483648'):
        for stream in (False, True):
            q=address(bound,stream=stream)
            if sys.platform=='linux':
                assert q.returncode==0, (bound,stream,q.stderr[:100])
                assert (json.loads(q.stdout)['result']['numeric']==42 if stream else q.stdout.strip()==b'I64(42)')
            else:
                assert q.returncode!=0 and not q.stdout and b'address limit requires Linux' in q.stderr
    (home/'study.jm').write_text('6*7\n')
    (home/'unselected.jm').write_text('5+7\n')
    (home/'sensor.csv').write_text('1,2,3\n')
    denied('--lean-root',d,'--','eval','2')
    denied('eval','6*7')
    denied('--','run','unselected.jm')
    for args in (['det','m'],['fft','missing'],['anova','a','b']):
        assert b'isolated command failed' in denied('--',*args)
    for name,args in cases.items():
        msg=denied('--input-bytes','2','--input','sensor.csv','--',*args).lower()
        assert b'input' in msg, (name,msg[:140])
        assert b'sensitive' in denied('--',*args,'clientSecret=PRIVATE_MARKER').lower()
    ok=invoke('run','--input','study.jm','--','run','study.jm')
    assert ok.returncode==0 and ok.stdout.strip()==b'42',(ok.returncode,ok.stdout[:50],ok.stderr[:100])
    msg=b'{"op":"replace","source":"6*7"}\n'
    for stream in ([],['--stream']):
        reply=invoke('run',*stream,'--','session','--json',stdin=msg)
        assert json.loads(reply.stdout)['result']['numeric']==42
        reply=invoke('run',*stream,'--','mcp',stdin=b'{"id":1,"method":"ping"}\n')
        assert json.loads(reply.stdout)['result']=={}
    assert set(p.name for p in home.iterdir())=={'.local','sensor.csv','study.jm','unselected.jm'}
    exe=(home/'.local/share/jmax-status-lab/jmax').resolve()
    exe.write_bytes(b'changed')
    assert b'changed' in denied('--','eval','6*7')
    print(json.dumps(dict(entries=len(cases),refused=2*len(cases),recovery=42,protocols=4,changed=True,address_cases=10)))

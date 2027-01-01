"""Regenerate metrics in memory and verify the two independent reference comparisons."""
import gzip
import json
from pathlib import Path
import subprocess
import sys
from score import score, SPEC

root=Path(__file__).resolve().parents[3]
base=root/'conformance/evidence/pressure-rc16'
studies=base.parent/'session-rc15/studies'
verify=root/'examples/conformance/survival-v1/verify.py'
if not __debug__ or SPEC['max_ratio']['tail_ns']!=1.30:
    raise ValueError('Use the published thresholds and enable assertions')
for host in ('linux','linux2'):
    d=base/host
    for label in ('ordinary','queues','cycle0','cycle1','cycle2','slice0','slice1','slice2'):
        with gzip.open(d/(label+'.json.gz'),'rt') as f:
            packet=json.load(f)
        if label in ('ordinary','queues'):
            assert packet['policy']==label
        else:
            assert packet['policy']=='continuous' and packet['cycle']==int(label[-1])
        fresh=score(packet)
        assert fresh==json.loads((d/(label+'.score.json')).read_text())
        print(host,label,[(task,row['shared']['missed']) for task,row in fresh.items() if row['shared']['missed']])
    subprocess.run([sys.executable,'-B',verify,'--native',d/'native.json','--browser',d/'browser.json',
                    '--R',studies/'r.txt','--Octave',studies/'octave.txt','--MATLAB',studies/'matlab.txt',
                    '--Julia',studies/'julia.txt'],check=True)
print('PASS 16 raw timing packets and two reference comparisons')

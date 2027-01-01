"""Regenerate metrics in memory and verify the two independent reference comparisons."""
import gzip
import json
from pathlib import Path
import subprocess
import sys
from score import score, SPEC
from free_score import score as unrestricted_affinity

root=Path(__file__).resolve().parents[3]
base=root/'conformance/evidence/square-rc18'
studies=base.parent/'session-rc15/studies'
verify=root/'examples/conformance/survival-v1/verify.py'
if not __debug__ or SPEC['max_ratio']['tail_ns']!=1.30:
    raise ValueError('Use the published thresholds and enable assertions')
for host in ('linux','linux2'):
    d=base/host
    for target,judge in ((d,score),(d/'free',unrestricted_affinity)):
        for study in ('original','confirm','fresh'):
          for cycle in range(3):
            label=study+str(cycle)
            with gzip.open(target/(label+'.json.gz'),'rt') as f:
                packet=json.load(f)
            assert packet['study']==study and packet['policy']=='continuous' and packet['cycle']==cycle
            if study=='fresh':
                for task in SPEC['workloads']:
                    edits=[e[0] for row in packet['records'] if row['task']==task and row['mode']=='shared'
                           for w in row['samples'] for e in w]
                    assert len(set(edits))==11*9*25
            fresh=judge(packet)
            assert fresh==json.loads((target/(label+'.score.json')).read_text())
            print(host,label,[(task,row['shared']['missed']) for task,row in fresh.items() if row['shared']['missed']])
    subprocess.run([sys.executable,'-B',verify,'--native',d/'native.json','--browser',d/'browser.json',
                    '--R',studies/'r.txt','--Octave',studies/'octave.txt','--MATLAB',studies/'matlab.txt',
                    '--Julia',studies/'julia.txt'],check=True)
print('PASS 36 raw timing packets and two reference comparisons')

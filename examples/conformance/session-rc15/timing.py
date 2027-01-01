"""Recompute all 528 session results, including every comparison above the tail budget."""
from pathlib import Path
from statistics import median
from math import isclose
import json,sys

root=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(root/'examples/conformance/performance'))
from workloads import SPEC, edits, expected
base=root/'conformance/evidence/session-rc15'
binary='c0d598f562843a623c87ded09eee45a6903c6539648fbf5d462e8e7dc92fca5a'

def analyze(folder,study,n):
    packet=json.loads((folder/(study+'.json')).read_text())
    cores=packet['cores']
    modes=['direct','pinned','legacy' if study=='initial' else 'shared']
    assert packet['binary']==binary and len(set(cores))==len(cores)==4
    times={}
    for entry in packet['records']:
        t,m,r=entry['task'],entry['mode'],entry['round']
        k=t,m,r
        assert k not in times and m in modes and t in SPEC['workloads'] and r in range(11)
        assert set(entry['affinity'])<=set(cores) and entry['affinity']
        if m in ('direct','shared'):assert entry['affinity']==cores
        windows=entry['samples']
        assert len(windows)==n
        p95=[]
        for w in windows:
            assert [q[0] for q in w]==list(edits(r))
            assert all(isclose(value,expected(t,i),**SPEC['tolerance']) and ns>0 for i,value,ns in w)
            p95.append(sorted(q[2] for q in w[4:])[19])
        times[k]=windows[0][0][2],p95
    assert len(times)==132
    print(folder.name,study)
    result={}
    for t in SPEC['workloads']:
        result[t]={}
        for m in modes:
            first=median(times[t,m,r][0] for r in range(11))
            p95=median(times[t,m,r][1][i] for r in range(11) for i in range(n))
            ratios=[median(times[t,m,r][1][i]/times[t,'pinned',r][1][i] for r in range(11)) for i in range(n)]
            failed=[i+1 for i,x in enumerate(ratios) if x>SPEC['max_ratio']['tail_ns']]
            result[t][m]=dict(first_ns=first,median_window_p95_ns=p95,ratios=ratios,missed=failed)
        print(t,[(m,round(result[t][m]['first_ns']/1e6,1),round(result[t][m]['median_window_p95_ns']/1e3,1),len(result[t][m]['missed'])) for m in modes])
    return result

if not __debug__: raise RuntimeError('Enable assertions')
for host in ('linux','linux2'):
    report={s:analyze(base/host,s,n) for s,n in [('initial',5),('shared',9)]}
    (base/host/'timing.json').write_text(json.dumps(report,indent=2)+'\n')

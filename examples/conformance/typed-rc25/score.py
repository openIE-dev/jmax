"""Reconstruct every paired window from raw values and scheduler counters."""
import json, math, sys
from pathlib import Path
from statistics import median
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here/'performance' if (here/'performance').is_dir() else here.parent/'performance'))
from workloads import SPEC, edits, expected
from vectors import vector
original='c0d598f562843a623c87ded09eee45a6903c6539648fbf5d462e8e7dc92fca5a'

def score(packet):
    if not __debug__:raise RuntimeError('enable validation')
    assert packet['binary']==original and len(set(packet['cores']))==4
    assert packet['candidate']=='36df12f1874e5e91530a69dc3c80519bf16f6735ede8d20a8896409385c4b2d6' and packet['policy'] in ('ordinary','queues','continuous')
    cycle=packet.get('cycle',0)
    assert cycle in (0,1,2) and (packet['policy']=='continuous' or cycle==0)
    rows={}
    modes=['direct','pinned','shared','plain']
    for rec in packet['records']:
        k=rec['task'],rec['mode'],rec['round']
        assert k not in rows and set(rec['affinity'])<=set(packet['cores']) and rec['affinity']
        assert rec['restored']==packet['cores']
        assert rec['chosen'] is None and rec['client']==packet['cores']
        if k[1]!='pinned':
            assert rec['affinity']==packet['cores']
        a,b=rec['caller']
        assert a==b and a[0]==2800000 and a[2]==0
        assert set(rec['scheduler'])=={'jmax','bwrap'} and len(rec['scheduler']['jmax'])==4
        for group in rec['scheduler'].values():
            assert group and all(v==[100000 if k[1]=='shared' else 2800000,a[1],0] for v in group)
        assert len(rec['samples'])==len(rec['accounting'])==9
        windows=[]
        for w,counts in zip(rec['samples'],rec['accounting']):
            assert [e[0] for e in w]==list(vector(packet['study'],k[0],k[2],len(windows)))
            assert all(math.isclose(v,expected(k[0],i),**SPEC['tolerance']) and t>0 for i,v,t in w)
            assert all(len(counts[name])==3 and all(type(x)==int and x>=0 for x in counts[name]) for name in ('engine','client'))
            windows.append([sorted(e[2] for e in w[4:])[19],*counts['engine'],*counts['client']])
        assert k[2] in range(11*cycle,11*(cycle+1))
        rows[k[0],k[1],k[2]-11*cycle]=windows
    assert len(rows)==176
    result={}
    for t in SPEC['workloads']:
        result[t]={}
        for mode in modes:
            def seq(i):
                return [rows[t,mode,r][i] for r in range(11)]
            ratios=[median(x[0]/rows[t,'pinned',r][i][0] for r,x in enumerate(seq(i))) for i in range(9)]
            misses=[i+1 for i,a in enumerate(ratios) if a>SPEC['max_ratio']['tail_ns']]
            summary=[median(row[j] for i in range(9) for row in seq(i)) for j in range(7)]
            result[t][mode]=dict(median=summary,ratios=ratios,missed=misses,
                first_ns=median(x['samples'][0][0][2] for x in packet['records'] if x['mode']==mode and x['task']==t),
                narrowed=sum(len(x['affinity'])<4 for x in packet['records'] if x['mode']==mode and x['task']==t))
    return result

if __name__=='__main__':
    for path in sys.argv[1:]:
        p=Path(path)
        packet=json.loads(p.read_text())
        result=score(packet)
        print(p, packet.get('candidate',original))
        for task,items in result.items():
            for mode,item in items.items():
                print(task,mode,item['median'][:4],item['missed'])
        p.with_suffix('.score.json').write_text(json.dumps(result,indent=2)+'\n')

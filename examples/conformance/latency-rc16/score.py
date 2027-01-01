"""Reconstruct every paired window from raw values and scheduler counters."""
import json, math, sys
from pathlib import Path
from statistics import median
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here/'performance' if (here/'performance').is_dir() else here.parent/'performance'))
from workloads import SPEC, edits, expected
original='c0d598f562843a623c87ded09eee45a6903c6539648fbf5d462e8e7dc92fca5a'

def score(packet):
    if not __debug__:raise RuntimeError('enable validation')
    assert packet['binary']==original and len(set(packet['cores']))==4
    rows={}
    modes=['direct','pinned','shared']
    for rec in packet['records']:
        k=rec['task'],rec['mode'],rec['round']
        assert k not in rows and set(rec['affinity'])<=set(packet['cores']) and rec['affinity']
        assert k[1]=='pinned' or rec['affinity']==packet['cores']
        assert len(rec['samples'])==len(rec['accounting'])==9
        windows=[]
        for w,counts in zip(rec['samples'],rec['accounting']):
            assert [e[0] for e in w]==list(edits(k[2]))
            assert all(math.isclose(v,expected(k[0],i),**SPEC['tolerance']) and t>0 for i,v,t in w)
            assert all(len(counts[name])==3 and all(type(x)==int and x>=0 for x in counts[name]) for name in ('engine','client'))
            windows.append([sorted(e[2] for e in w[4:])[19],*counts['engine'],*counts['client']])
        rows[k]=windows
    assert len(rows)==132
    result={}
    for t in SPEC['workloads']:
        result[t]={}
        for mode in modes:
            def seq(i):
                return [rows[t,mode,r][i] for r in range(11)]
            ratios=[median(x[0]/rows[t,'pinned',r][i][0] for r,x in enumerate(seq(i))) for i in range(9)]
            misses=[i+1 for i,a in enumerate(ratios) if a>SPEC['max_ratio']['tail_ns']]
            summary=[median(row[j] for i in range(9) for row in seq(i)) for j in range(7)]
            result[t][mode]=dict(median=summary,ratios=ratios,missed=misses)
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

"""Interleave 55 pairs of delivery tail samples, retaining the original timing budget."""
import sys,os,json
from pathlib import Path
from statistics import median
sys.path.insert(0,str(Path("performance").resolve()))
from measure import block,SPEC,COMMANDS,fingerprint
baseline,candidate=sys.argv[1:3]
SPEC['cpu']=int(sys.argv[3])
os.sched_setaffinity(0,{SPEC["cpu"]})
os.environ['RAYON_NUM_THREADS']='1'
result=dict(cpu=SPEC['cpu'],engines=[fingerprint(x) for x in (baseline,candidate)],series={})
for group in ('control','candidate'):
    result['series'][group]=[]
for i in range(55):
    for group in (('control','candidate') if i%2==0 else ('candidate','control')):
        COMMANDS['baseline'][0]=baseline
        COMMANDS['candidate'][0]=candidate if group=='candidate' else baseline
        pair={}
        for role in (('baseline','candidate') if i%2==0 else ('candidate','baseline')):
            b=block("delivery",role,i%11,False)
            pair[role]=sorted(row[2] for row in b["requests"][1+SPEC["warmups"]:])[19]
        result['series'][group].append([pair['baseline'],pair['candidate']])
for k,series in result['series'].items():
    ratios=[b/a for a,b in series]
    print(k,median(ratios),[round(median(ratios[i:i+11]),4) for i in range(0,55,11)],'budget',SPEC["max_ratio"]["tail_ns"])
Path("tail.json").write_text(json.dumps(result)+'\n')

"""Keep the original 1,296 locations even when a host or packet is absent."""
from pathlib import Path
import gzip
import json
from statistics import median
import sys

from recheck import base, references, observe, breakdown, studies, hosts, tasks
from continuity import require


def read(p):
    return json.loads(p.read_bytes())


def previous(folder):
    result={}
    old=read(folder.parent/'latency-rc24/totals.json')['worker']
    for level in ('tier0','tier2'):
        for name in studies:
            for row in old[level][name]['windows']:
                key = (level,name,*row['window'])
                require(key not in result and row['passed']==(row['ratio']<=1.30), 'old window identity')
                result[key]=row
    require(len(result)==1296 and sum(not r['passed'] for r in result.values())==31, 'old misses')
    return result


def observations(folder):
    reference, _ = references()
    old = previous(folder)
    rows=[]
    for level in ('tier0','tier2'):
        for study in studies:
            for host in hosts:
                for i in range(3):
                    group=folder/host/level
                    raw=group/f'{study}{i}.json.gz'
                    saved=group/f'{study}{i}.score.json'
                    require(raw.exists()==saved.exists(), 'unpaired files')
                    if raw.exists():
                        with gzip.open(raw, 'rt') as stream:
                            packet=json.load(stream)
                        require((packet['study'],packet['fixed'],packet['cycle'],packet['policy'])
                                ==(study,int(level[-1]),i,'continuous'), 'packet mismatch')
                        scores=observe(packet,reference)
                        require(scores==read(saved),'score mismatch')
                    for task in tasks:
                        for w in range(9):
                            key=(level,study,host,i+1,task,w+1)
                            before=old[key]
                            row=dict(location=list(key),before=before['ratio'])
                            if raw.exists():
                                values=scores[task]
                                row['ratio']=values['shared']['ratios'][w]
                                row['plain']=values['plain']['ratios'][w]
                                row['times']=breakdown(packet,task,w)
                                pairs={}
                                for r in packet['records']:
                                    if r['task']==task:
                                        pairs[r['mode'],r['round']]=sorted(t[2] for t in r['samples'][w][4:])[19]
                                rounds=range(i*11,(i+1)*11)
                                ratios=[pairs['shared',k]/pairs['pinned',k] for k in rounds]
                                require(row['ratio']==median(ratios),'paired ratio')
                                row['pairs']=[[pairs['pinned',k],pairs['shared',k]] for k in rounds]
                                row['votes']=sum(x<=1.30 for x in ratios)
                                row['vs_plain']=median(pairs['shared',k]/pairs['plain',k] for k in rounds)
                            rows.append(row)
    return rows


def summarize(rows):
    baseline=previous(base)
    require(len(rows)==len(baseline) and all(tuple(r["location"]) in baseline and
            r["before"]==baseline[tuple(r["location"])]["ratio"] for r in rows),"changed baseline")
    panels={}
    for level in ('tier0','tier2'):
        part=[r for r in rows if r['location'][0]==level]
        require(len(part)==648 and len({tuple(r['location']) for r in part})==648,'missing or repeated location')
        observed=[r for r in part if 'ratio' in r]
        require(all((r['votes']>=6)==(r['ratio']<=1.30) and 0<=r['votes']<=11 for r in observed),'paired majority')
        prior=sum(r['before']>1.30 for r in part)
        require(prior==(30 if level=='tier0' else 1),'prior count')
        cleared=sum(r['before']>1.30 and r['ratio']<=1.30 for r in observed)
        repeated=sum(r['before']>1.30 and r['ratio']>1.30 for r in observed)
        new=sum(r['before']<=1.30 and r['ratio']>1.30 for r in observed)
        passed=sum(r['ratio']<=1.30 for r in observed)
        pending=648-len(observed)
        panels[level]=dict(passed=passed,default=sum(r['plain']<=1.30 for r in observed),
            cleared=cleared,repeated=repeated,new=new,pending=pending,prior_pending=prior-cleared-repeated,
            qualified=passed==648 and not (new or repeated or pending))
    return panels


def report():
    records=observations(base)
    return dict(summary=summarize(records),records=records)


if __name__=='__main__':
    result=report()
    if sys.argv[1:]==['--report']:
        print(json.dumps(result,indent=2,allow_nan=False))
    else:
        require(result==read(base/'windows.json'),'saved results changed')
        print(json.dumps(result['summary'],indent=2))
        if '--require-all' in sys.argv and not all(r['qualified'] for r in result['summary'].values()):
            raise SystemExit('Worker qualification incomplete')

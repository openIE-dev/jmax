"""Reconstruct scores by window and compare every reply with independent calculations."""
import argparse
import gzip
import json
import math
from pathlib import Path
from statistics import median
import sys
from score import score, SPEC, expected
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"paired-rc19"))
from reference.inputs import rows

here = Path(__file__).resolve().parent
base = here.parents[2]/'conformance/evidence/worker-rc21'
studies = ('original','confirm','fresh')
modes = ('direct','pinned','shared','plain')
hosts = ('linux','linux2')
tasks = tuple(SPEC['workloads'])
limit = SPEC['max_ratio']['tail_ns']
if not __debug__ or limit != 1.30 or SPEC['tolerance'] != dict(abs_tol=1e-10,rel_tol=1e-10):
    raise RuntimeError('Enable assertions and use the original budgets')


def references():
    data=base.parent/'fair-rc18/reference'
    actual=(data/'inputs.tsv').read_text()
    assert actual==''.join(rows())
    pairs=[tuple(map(int,r.split()[:2])) for r in actual.splitlines()]
    assert len(pairs)==len(set(pairs))==29700
    ref={}
    details={}
    for name,version in [('julia','Julia 1.13.5'),('octave','Octave 11.3.0'),('r','R version 4.6.2 (2026-10-29)')]:
        metadata,*lines=(data/(name+'.tsv')).read_text().splitlines()
        assert metadata==version
        differences={k:[] for k in tasks}
        answers={}
        for (t,k),line in zip(pairs,lines,strict=True):
            x,y,raw=line.split()
            assert (int(x),int(y))==(t,k)
            task=tasks[t-1]
            value=float(raw)
            control=expected(task,k)
            assert math.isfinite(value) and math.isclose(control,value,**SPEC['tolerance']), (metadata,task,k,control,value)
            answers[task,k]=value
            differences[task].append(abs(value-control))
        ref[name]=answers
        details[name]=dict(version=metadata,inputs=len(answers),
            worst_absolute={k:max(v) for k,v in differences.items()})
    return ref,details


def observe(packet,ref):
    scores=score(packet)
    priorities=set()
    counts={mode:0 for mode in modes}
    for row in packet['records']:
        mode=row['mode']
        during = 100000 if mode=='shared' else 2800000
        assert set(row['scheduler'])=={'jmax','bwrap'}
        assert len(row['scheduler']['jmax'])==4
        for threads in row['scheduler'].values():
            assert threads
            for quantum,priority,policy in threads:
                assert policy==0
                priorities.add(priority)
                assert quantum==during
        for window in row['samples']:
            for edit,value,ns in window:
                assert all(math.isclose(value,answers[row['task'],edit],**SPEC['tolerance'])
                           for answers in ref.values())
                counts[mode]+=1
    assert len(priorities)==1 and all(c==9900 for c in counts.values())
    return scores


def breakdown(packet,task,index):
    # Independent medians are descriptive. Scoring uses paired observations.
    values={}
    for mode in ('pinned','shared','plain'):
        group=[r for r in packet['records'] if r['mode']==mode and r['task']==task]
        assert len(group)==11
        counts=[r['accounting'][index] for r in group]
        values[mode]=dict(
            tail=median(sorted(x[2] for x in r['samples'][index][4:])[19] for r in group),
            cpu=median(c['engine'][0] for c in counts),
            queue=median(c['engine'][1] for c in counts),
            client=median(c['client'][1] for c in counts))
    return values


def review(study,level,ref,prior):
    prior=prior['tier'+str(level)][study]
    previous={tuple(row['window']) for row in prior['windows'] if row['plain_ratio']>limit}
    results=[]
    first=[]
    for host in hosts:
        target=base/host/('tier'+str(level))
        for cycle in range(3):
            key=study+str(cycle)
            with gzip.open(target/(key+'.json.gz'),'rt') as f:
                packet=json.load(f)
            assert packet['study']==study and packet['policy']=='continuous' and packet['fixed']==level and packet['cycle']==cycle
            assert len(packet['load'])==2 and all(s.startswith('some avg10=') for s in packet['load'])
            now=observe(packet,ref)
            assert now==json.loads((target/(key+'.score.json')).read_text())
            for task,mapping in now.items():
                first.append(mapping['shared']['first_ns'])
                for w,ratio in enumerate(mapping['shared']['ratios'],1):
                    slot=(host,cycle+1,task,w)
                    # Compare matched rounds, never a quotient of aggregate medians.
                    by_mode={}
                    for r in packet['records']:
                        if r['task']==task:
                            by_mode[r['mode'],r['round']]=sorted(x[2] for x in r['samples'][w-1][4:])[19]
                    rounds=range(cycle*11,(cycle+1)*11)
                    def paired(a,b):
                        return median(by_mode[a,i]/by_mode[b,i] for i in rounds)
                    assert ratio==paired('shared','pinned')
                    # Both variants are scored independently against the fixed control.
                    results.append(dict(vs_plain=paired('shared','plain'),plain_ratio=paired('plain','pinned'),window=list(slot),ratio=ratio,passed=ratio<=limit,previous=slot in previous,
                                        times=breakdown(packet,task,w-1)))
    assert len(results)==216 and sum(r['previous'] for r in results)==len(previous)
    return dict(passed=sum(r['passed'] for r in results),
        hosts={h:sum(r['passed'] for r in results if r['window'][0]==h) for h in hosts},
        same_misses=sum(r['previous'] and not r['passed'] for r in results),
        other_misses=sum(not r['previous'] and not r['passed'] for r in results),
        median=median(r['ratio'] for r in results),worst=max(r['ratio'] for r in results),
        median_first_ns=median(first),windows=results)


def run():
    ref,details=references()
    prior=json.loads((base.parent/'paired-rc19/totals.json').read_text())
    assert details==prior['references']
    groups={'tier'+str(level):{name:review(name,level,ref,prior['panels']) for name in studies} for level in (2,0)}
    for level, rows in groups.items():
        windows=[r for g in rows.values() for r in g['windows']]
        assert len(windows)==648
        assert sum(r['previous'] for r in windows)==(2 if level=='tier0' else 19)
    return dict(references=details,worker=groups)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--report',action='store_true')
    group.add_argument('--require-all',action='store_true')
    args=parser.parse_args()
    result=run()
    if args.report:
        print(json.dumps(result,indent=2,allow_nan=False))
    else:
        assert result==json.loads((base/'totals.json').read_text())
        print('PASS 36 packets, 1296 worker windows and 1425600 numerical replies')
        failures=0
        for level, rows in result['worker'].items():
            windows=[r for g in rows.values() for r in g['windows']]
            for mode in ('ratio','plain_ratio'):
                missing=[r for r in windows if r[mode]>limit]
                repeated=sum(r['previous'] for r in missing)
                print(level,mode,648-len(missing),'passed',repeated,'repeated',len(missing)-repeated,'other')
                failures+=len(missing)
        if args.require_all and failures:
            raise SystemExit('Contention remains above 1.30')

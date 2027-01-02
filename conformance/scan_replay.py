"""Verify the two-host single-scan study and the associated native controls."""
import subprocess

ID = "stream-rc23"
PIN = "827649e7d8da1371c1b88c21947d1355bdabc6ac53a8343dcbae2fd9d66791b0"


def check(base, load, digest):
    def require(ok, reason):
        if not ok:
            raise ValueError("Stream study " + reason)
    path = base/"evidence"/ID
    source = base.parent/"examples/conformance"/ID
    manifest = path/"manifest.json"
    require(digest(manifest) == PIN, "manifest")
    evidence = load(manifest)
    for folder, section in ((path, "files"), (source, "sources")):
        for name, expected in evidence[section].items():
            item = folder/name
            require(item.is_file() and digest(item) == expected, name)
    for f in (manifest,):
        p = subprocess.run(["ssh-keygen","-Y","verify","-f",path.parent/"notebook-rc2/allowed_signers",
                            "-I","jmax-build","-n","jmax-build","-s",str(f)+".sig"],
                           input=f.read_bytes(),capture_output=True,timeout=10)
        require(p.returncode == 0,"signature")
    import math
    import statistics
    summary=load(path/'totals.json')
    require(summary['references']==load(path.parent/'fair-rc18/reference/summary.json') and
            set(summary['references'])=={'julia','octave','r'} and
            all(x['inputs']==29700 for x in summary['references'].values()),'references')
    previous=load(path.parent/'worker-rc21/totals.json')['worker']
    folder=path
    require(set(summary['worker'])=={'tier0','tier2'},'load levels')
    for level,groups in summary['worker'].items():
        prior={(s,*r['window']) for s,p in previous[level].items() for r in p['windows'] if not r['passed']}
        require(len(prior)==(18 if level=='tier0' else 10),'prior failures')
        require(set(groups)=={'original','confirm','fresh'},'studies')
        for study,panel in groups.items():
            expected=[]
            first=[]
            for host in ('linux','linux2'):
                for i in range(3):
                    scores=load(folder/host/level/(study+str(i)+'.score.json'))
                    require(set(scores)=={'harvest','projection','delivery','variance'},'tasks')
                    for name,task in scores.items():
                        require(set(task)=={'shared','pinned','direct','plain'} and
                                task['plain']['narrowed']==0 and task['shared']['narrowed']==0,'policies')
                        first.append(task['shared']['first_ns'])
                        values=task['shared']['ratios']
                        require(len(values)==9 and all(math.isfinite(v) and v>0 for v in values)
                                and task['shared']['missed']==[j+1 for j,v in enumerate(values) if v>1.30],
                                'live ratios')
                        for w,value in enumerate(values,1):
                            key=[host,i+1,name,w]
                            expected.append(dict(window=key,ratio=value,passed=value<=1.30,previous=(study,*key) in prior,plain_ratio=task['plain']['ratios'][w-1]))
            require(len(expected)==len(panel['windows'])==216,'window count')
            for record,fields in zip(panel['windows'],expected):
                times=record['times']
                require(record==fields|{'times':times,'vs_plain':record['vs_plain']} and math.isfinite(record['vs_plain']) and record['vs_plain']>0,'window identities')
                require(set(times)=={'shared','pinned','plain'} and all(
                    set(m)=={'tail','cpu','queue','client'} and m['tail']>0
                    and all(type(x)==int and x>=0 for x in m.values()) for m in times.values()),'timing detail')
            hits={h:sum(r['passed'] for r in expected if r['window'][0]==h) for h in ('linux','linux2')}
            require(panel['hosts']==hits and panel['passed']==sum(hits.values())
                    and panel['same_misses']==sum(not r['passed'] and r['previous'] for r in expected)
                    and panel['other_misses']==sum(not r['passed'] and not r['previous'] for r in expected)
                    and panel['median_first_ns']==statistics.median(first)
                    and panel['median']==statistics.median(r['ratio'] for r in expected)
                    and panel['worst']==max(r['ratio'] for r in expected),'summary')
    arm=load(path/'arm64/native.json')
    cases=load(base.parent/'examples/conformance/release-rc13/entry_cases.json')
    require(len(cases)==100 and arm['cases'].keys()==cases.keys()
            and all(set(row.get('minima',{}))=={'work','depth','heap-bytes'}
                    and all(type(n) is int and n>1 for n in row['minima'].values())
                    and row['exit']==0 and row['bytes']>0 for row in arm['cases'].values()),
            'direct command boundaries')

    linux = '1cf3b9bedf5dc80d83857a050609bf6d4283eb18fe0b71298928672e607ef318'
    require(arm['sha256']=='759ab0f125d07ca11c2f0cb4ffa3abe996ec9144d291a39088e61309da602659',
            'ARM64 build')
    release=load(path/'distribution.json')
    require([r['format'] for r in release]==['aarch64-apple-darwin','x86_64-pc-windows-msvc',
            'x86_64-unknown-linux-gnu','x86_64-unknown-linux-gnu'] and release[-2]['binary']==linux
            and release[-1]['binary']=='b619d411b2e327363b935af25c8e1bb3feb81766519d52f3b5e7d9bf0a0aba17'
            and all(r['components']==425 for r in release),'archive inventory')
    for name, n, reference in [('science',7,'expected'),('marker',11,'reference')]:
        result=load(path/'arm64'/(name+'-result.json'))
        require(result['engine']==arm['sha256'] and len(result['observed'])==len(result[reference])==n
                and all(math.isclose(a,b,abs_tol=1e-9,rel_tol=1e-9)
                        for a,b in zip(result['observed'],result[reference])),'observer control')
    for host in ('linux','linux2'):
        lifecycle=load(path/host/'lifecycle.json')
        require(lifecycle==dict(entries=100,refused=200,recovery=42,protocols=4,
                               changed=True,address_cases=10),'installer checks')
        answers=load(path/host/'native-report.json')['answers']
        budget=load(path/host/'json-limits.json')
        require(len(budget)==124 and budget.keys()==answers.keys(),'budget cases')
        for key,record in budget.items():
            limits=record['limits']
            require(set(limits)=={'work','depth','heap-bytes','input-bytes','output-bytes'}
                    and all(type(n) is int and n>1 for n in limits.values())
                    and record['refusals']==dict(batch=list(limits),stream=list(limits)),
                    'budget boundary '+key)
        report=load(path/host/'parity.json')
        require(report['answers']=={k:r['value'] for k,r in answers.items()}
                and set(report['retained'])=={'Julia','R','Octave','MATLAB'},'bounded answers')
        for name,engine in report['retained'].items():
            require(engine['source']==digest(path.parent/'session-rc15/studies'/(name.lower()+'.txt'))
                    and engine['results'].keys()==answers.keys()
                    and all(0<=v['error']<=v['atol'] for v in engine['results'].values()),
                    'budget reference '+name)
    reports=load(path/'comparisons.json')
    for host,sha,arch in [('arm64',arm['sha256'],'aarch64'),('linux',linux,'x86_64'),('linux2',linux,'x86_64')]:
        record=host+'/native-report.json'
        data=load(path/record)
        require(data['binary']==sha and data['version']=='0.1.34-rc.23' and data['system']=='Linux'
                and data['machine']==arch and len(data['answers'])==124
                and set(reports[record])=={'Julia','R','Octave','MATLAB'},'native provenance')
        for name,report in reports[record].items():
            require(report['reference']==digest(path.parent/'session-rc15/studies'/(name.lower()+'.txt'))
                    and report['passed']==124 and report['failures']=={},'reference comparison')
        exact=load(path/host/('arm-integrals.json' if host=='arm64' else 'integrals.json'))
        require(exact['binary']==sha and len(exact['results'])==38 and exact['corruptions']==9
                and len(exact['rejected'])==12,'symbolic replay')
    corrected=path/'status24'
    before=load(path/'linux/isolated.json')['cases']
    failures={k for k,v in before.items() if 'missing grant' in v.get('error','')}
    current=load(corrected/'isolated.json')
    accepted=current['cases']
    require(current['sha256']==release[-1]['binary'] and len(failures)==36
            and accepted.keys()==cases.keys() and all(r.get('exit')==0 and
            (not r['files'] or r.get('withheld') is True) and
            set(r['minima'])=={'work','depth','heap-bytes'} for r in accepted.values()),
            'corrected command statuses')
    require(sum(bool(v['files']) for v in accepted.values())==56
            and set(load(corrected/'refusals.json')['corrected'])==failures,'grant coverage')
    new=load(corrected/'native-report.json')
    require(new['binary']==current['sha256'] and new['version']=='0.1.34-rc.24'
            and new['answers']==load(path/'linux2/native-report.json')['answers']
            and load(corrected/'lifecycle.json')==load(path/'linux2/lifecycle.json'),
            'status release compatibility')
    require(load(corrected/'arm64-native.json')['sha256']=='bf69a30369b0a3e48941a75b6e12f4fe9d526c1b5bc34ce6b1c3f3b8580be534',
            'corrected ARM64 binary')
    direct=load(corrected/'arm64-native.json')['cases']
    require(direct.keys()==accepted.keys() and all(
        'error' not in r and r['exit']==0 and r['bytes']>0
        and set(r['minima'])=={'work','depth','heap-bytes'}
        and all(type(n) is int and n>1 for n in r['minima'].values())
        for run in (direct,accepted) for r in run.values()), 'rc.24 command boundaries')
    require(load(corrected/'json-limits.json')==load(path/'linux2/json-limits.json'),
            'rc.24 combined budgets')
    results=reports['status24/native-report.json']
    require(results==reports['linux2/native-report.json'], 'rc.24 export comparison')
    integrals=load(corrected/'integrals.json')
    require(integrals['binary']==current['sha256'] and len(integrals['results'])==38
            and integrals['corruptions']==9 and len(integrals['rejected'])==12,
            'rc.24 symbolic replay')
    return evidence['tested']

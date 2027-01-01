"""Verify independent Linux scheduling, Windows replay and native budgets."""
import json
import re
import subprocess

ID = "worker-rc21"
PIN = "fae455110a7aaa3f2764611c885bb59edcd536dd28f644a37e793a71d44c5cfb"


def check(base, load, digest):
    def require(ok, reason):
        if not ok:
            raise ValueError("Worker study " + reason)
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
    previous=load(path.parent/'paired-rc19/totals.json')['panels']
    folder=path
    require(set(summary['worker'])=={'tier0','tier2'},'load levels')
    for level,groups in summary['worker'].items():
        prior={(s,*r['window']) for s,p in previous[level].items() for r in p['windows'] if r['plain_ratio']>1.30}
        require(len(prior)==(2 if level=='tier0' else 19),'prior failures')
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
    import datetime
    import gzip
    import hashlib
    from copy import deepcopy
    receipt=load(path/'windows/receipt.json')
    raw=gzip.decompress((path/'windows/result.json.gz').read_bytes())
    result=json.loads(raw)
    require(receipt['workflow']=='windows' and receipt['system']=='Windows'
            and receipt['architecture']=='AMD64' and receipt['inputs']==[]
            and receipt['file']=='result.json' and receipt['status']=='requires independent review'
            and datetime.datetime.fromisoformat(receipt['utc']).utcoffset()==datetime.timedelta(0)
            and hashlib.sha256(raw).hexdigest()==receipt['sha256'],'Windows receipt')
    require(result['version']=='jmax 0.1.33' and result['os'].startswith('Microsoft Windows NT ')
            and result['archive']=='c40610fd139ee44c28d1810edee8edbf6ced7847ecb644b16af75172bf17a8e3'
            and result['binary'].lower()=='0bdace82c353cf9340c131ce9c8c22bd3a33f3c316f7c7945b67dd849fd29179',
            'Windows published hashes')
    queue=deepcopy(load(path.parent/'paired-rc19/reviewed.json'))
    queue['reports']['windows']=dict(sha256=receipt['sha256'],utc=receipt['utc'],exact=True,source=ID)
    queue['workflows']['windows']['status']='replayed'
    queue['pending'].remove('windows')
    queue['covered']+=1
    require(queue==load(path/'reviewed.json') and queue['covered']==436
            and queue['pending']==['rf','wolfram'],'archived evidence')
    arm=load(path/'arm64/native.json')
    cases=load(base.parent/'examples/conformance/release-rc13/entry_cases.json')
    require(len(cases)==100 and arm['cases'].keys()==cases.keys()
            and all(set(row.get('minima',{}))=={'work','depth','heap-bytes'}
                    and all(type(n) is int and n>1 for n in row['minima'].values())
                    and row['exit']==0 and row['bytes']>0 for row in arm['cases'].values()),
            'direct command boundaries')
    limits=load(path/'windows/limits.json')
    require(limits['denied']==2 and limits['recovered']==42 and limits['cases'].keys()==cases.keys()
            and all(row==dict(WORK_LIMIT=78,DEPTH_LIMIT=79,HEAP_BYTES=80)
                    for row in limits['cases'].values()),'Windows limits')
    reports=load(path/'comparisons.json')
    for record,sha,platform,version in [
            ('windows/native-report.json',result['binary'].lower(),'Windows','0.1.33'),
            ('windows/rc22.json',limits['binary'],'Windows','0.1.34-rc.22'),
            ('arm64/native-report.json',arm['sha256'],'Linux','0.1.34-rc.22')]:
        data=load(path/record)
        require(data['binary']==sha and data['version']==version and data['system']==platform
                and len(data['answers'])==124,'native provenance')
        require(set(reports[record])=={'Julia','R','Octave','MATLAB'},'comparison inventory')
        for name,report in reports[record].items():
            require(report['reference']==digest(path.parent/'session-rc15/studies'/(name.lower()+'.txt'))
                    and report['passed']==124-len(report['failures'])
                    and (version=='0.1.33' or report['passed']==124),'reference comparison')
    return evidence['tested']

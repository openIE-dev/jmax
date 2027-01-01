"""Check CPU scheduling, retained misses, three independent references and project separation."""
import json
import re
import subprocess

ID = "fair-rc18"
PIN = "176f89d6cd6495f098c0a931b49b31a942e18d326197ac512ee98377c1418eb0"


def check(base, load, digest):
    def require(ok, reason):
        if not ok:
            raise ValueError("Fair session " + reason)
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
    require(summary['references']==load(path/'reference/summary.json') and
            set(summary['references'])=={'julia','octave','r'} and
            all(x['inputs']==29700 for x in summary['references'].values()),'references')
    previous=load(path.parent/'startup-rc18/totals.json')
    prior={(s,*m['window']) for s,report in previous.items() for m in report['missed']}
    require(len(prior)==32 and all(key[1]=='linux2' for key in prior),'prior failures')
    require(set(summary['panels'])=={'tier0','tier2'},'load levels')
    for level,groups in summary['panels'].items():
        require(set(groups)=={'original','confirm','fresh'},'studies')
        for study,panel in groups.items():
            expected=[]
            first=[]
            for host in ('linux','linux2'):
                for i in range(3):
                    scores=load(path/host/level/(study+str(i)+'.score.json'))
                    require(set(scores)=={'harvest','projection','delivery','variance'},'tasks')
                    for name,task in scores.items():
                        require(set(task)=={'shared','pinned','direct'} and task['shared']['narrowed']==0,'policies')
                        first.append(task['shared']['first_ns'])
                        values=task['shared']['ratios']
                        require(len(values)==9 and all(math.isfinite(v) and v>0 for v in values)
                                and task['shared']['missed']==[j+1 for j,v in enumerate(values) if v>1.30],
                                'live ratios')
                        for w,value in enumerate(values,1):
                            key=[host,i+1,name,w]
                            expected.append(dict(window=key,ratio=value,passed=value<=1.30,previous=(study,*key) in prior))
            require(len(expected)==len(panel['windows'])==216,'window count')
            for record,fields in zip(panel['windows'],expected):
                times=record['times']
                require(record==fields|{'times':times},'window identities')
                require(set(times)=={'shared','pinned'} and all(
                    set(m)=={'tail','cpu','queue','client'} and m['tail']>0
                    and all(type(x)==int and x>=0 for x in m.values()) for m in times.values()),'timing detail')
            hits={h:sum(r['passed'] for r in expected if r['window'][0]==h) for h in ('linux','linux2')}
            require(panel['hosts']==hits and panel['passed']==sum(hits.values())
                    and panel['same_misses']==sum(not r['passed'] and r['previous'] for r in expected)
                    and panel['other_misses']==sum(not r['passed'] and not r['previous'] for r in expected)
                    and panel['median_first_ns']==statistics.median(first)
                    and panel['median']==statistics.median(r['ratio'] for r in expected)
                    and panel['worst']==max(r['ratio'] for r in expected),'summary')
    projects=load(path/'projects.json')
    require(set(projects)=={'receiver','marker'} and all(
        v['denied']==v['replays']==12 and v['reopened'] in projects and v['reopened']!=k and
        len(v['values'])==(5 if k=='receiver' else 11) for k,v in projects.items()),'independent files')
    logs=(path/'study-review.log').read_text()
    require('Ran 4 tests' in logs and logs.count('"numeric_match": true')==2 and 'OK' in logs,'study reviewer')
    launch=(path/'launcher.log').read_text()
    require('Ran 5 tests' in launch and 'OK' in launch and '"entries": 100' in launch
            and '"refused": 200' in launch and '139810000.0' in launch,'launcher controls')
    pulse=load(path/'pulse57.json')
    require(pulse['binary']=='ce1285bad7e8ee89f3a6b24e6a1c52c3b0b4c1465b5b1348d8b9e42b6669cb65'
            and pulse['corruptions']==9 and len(pulse['rejected'])==12 and
            len(pulse['results'])==38,'symbolic controls')
    require(len(load(path/'rf57.json'))==3,'RF controls')
    stream=load(path/'stream19.json')
    require(stream['binary']=='2235da140db367ddf8488e658401116d0cebcc3b80ff1b5dda1a406c48ef4f3d'
            and stream['edges']==24 and stream['cases']==124 and stream['deficits']==1240 and
            stream['installer']=={'entries':100,'refused':200,'changed':True,'protocols':4,
                                  'address_cases':10,'recovery':42},'native stream checks')
    workspace=(path/'workspace19.log').read_text()
    totals=re.findall(r'test result: ok[.] (\d+) passed; (\d+) failed; (\d+) ignored;',workspace)
    require([sum(map(int,column)) for column in zip(*totals)]==[3160,0,2]
            and 'unavailable_counter_is_rejected_before_selecting_rapl ... ok' in workspace
            and 'snapshots_are_monotonic_cumulative_across_three_reads ... ok' in workspace,
            'workspace regression')
    require('PASS 24 tight work limits' in (path/'boundaries19.log').read_text() and
            'jmax 0.1.33' in (path/'installer19.log').read_text(),'release rollback and frame controls')
    budgets=load(path/'json-limits.json')
    expect=load(path.parent/'session-rc15/studies/native.json')
    require(len(budgets)==124 and budgets.keys()==expect.keys(),'JSON cases')
    keys={'input-bytes','output-bytes','depth','work','heap-bytes'}
    for key,study in budgets.items():
        flags=study['limits']
        require(set(flags)==keys and all(type(x)==int and x>1 for x in flags.values()) and
                set(study['refusals'])=={'batch','stream'} and
                all(len(u)==5 and set(u)==keys for u in study['refusals'].values()) and
                re.fullmatch('[a-f0-9]{64}',study['reply']),'JSON limits '+key)
    require(budgets['abs']['limits']['work']==363,'JSON EOF cost')
    slots=load(path/'slots.json')
    require(slots==[dict(width=w,tool=t,slots=4,available_after=1,refusals=n,recoveries=n+1)
                    for w in (390,1280) for t,n in [('notebook',4),('studio',16)]],
            'worker capacity and recovery')
    queue=load(path/'workflows.json')
    archived=load(path.parent/'startup-rc18/workflows.json')
    require(set(queue)==set(archived) and all(
        len(v['lines'])==1 and v['sha256']==archived[k]['sha256'] and v['status']=='pending'
        for k,v in queue.items()),'pending workflows')
    return evidence['tested']

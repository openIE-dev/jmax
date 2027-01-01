"""Check CPU scheduling, retained misses, three independent references and project separation."""
import json
import re
import subprocess

ID = "paired-rc19"
PIN = "b4f9cb550a862e650debbc23b8256828e2acd6ea2460acde07effea3bb02ab2a"


def check(base, load, digest):
    def require(ok, reason):
        if not ok:
            raise ValueError("Paired session " + reason)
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
    previous=load(path.parent/'fair-rc18/totals.json')['panels']
    for variant,folder in [('panels',path/'local21'),('local20',path/'local20'),('experiment',path)]:
        require(set(summary[variant])=={'tier0','tier2'},'load levels')
        for level,groups in summary[variant].items():
            comparator=summary['local20'] if variant=='panels' else previous
            prior={(s,*r['window']) for s,p in comparator[level].items() for r in p['windows'] if not r['passed']}
            require(variant=='panels' or len(prior)==(9 if level=='tier0' else 10),'prior failures')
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
                                    task['plain']['narrowed']==0 and 0<=task['shared']['narrowed']<=11 and
                                    (variant!='experiment' or task['shared']['narrowed']==0),'policies')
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
    for a,b in [('parity','parity21'),('dense','dense21'),('json-limits','limits21')]:
        require(load(path/(a+'.json'))==load(path/(b+'.json')),'Linux preview comparison '+b)
    require((source/'client20.py').read_bytes().startswith((source/'locality.py').read_bytes())
            and (source/'client21.py').read_bytes().startswith((source/'locality.py').read_bytes()),'client method')
    cubes=load(path/'cubes.json')
    require(len({r['source'] for r in cubes})==len(cubes)==110 and
            all(math.isfinite(r['candidate']) and math.isclose(r['candidate'],r['expected'],rel_tol=2e-15)
                and math.isclose(r['candidate'],r['prior'],rel_tol=2e-15) for r in cubes),'literal cubes')
    require('PASS three expressions' in (path/'controls21.log').read_text()
            and 'PASS 24 tight work limits' in (path/'boundaries21.log').read_text()
            and 'jmax 0.1.33' in (path/'installer21.log').read_text(),'cube client and rollback')
    projects=load(path/'projects.json')
    require(set(projects)=={'receiver','marker'} and all(
        v['denied']==v['replays']==12 and v['reopened'] in projects and v['reopened']!=k and
        len(v['values'])==(5 if k=='receiver' else 11) for k,v in projects.items()),'independent files')
    pulse=load(path/'pulse58.json')
    require(pulse['binary']=='a2e746e77ebeaacc481c2dcda7447d64e6fce731824ca942173f49000de84160'
            and pulse['corruptions']==9 and len(pulse['rejected'])==12 and
            len(pulse['results'])==38,'symbolic controls')
    require(len(load(path/'rf58.json'))==3,'RF controls')
    dense=load(path/'dense.json')
    costs={'trace(matmul(ones(48,48),ones(48,48)))':0,
           'trace(matmul(ones(49,50),ones(50,49)))':120050,
           'trace(inv(eye(8)))':1024,'trace(chol(eye(9)))':729,
           'solve(eye(3),[1,2,3])':36,'eig(eye(5))':250,
           'qr(ones(7,3))':210,'svd(eye(4))':128}
    require(dense.keys()==costs.keys() and all(
        x['after']-x['before']==x['charge']==costs[k] and x['before']>0 and
        re.fullmatch('[a-f0-9]{64}',x['reply']) for k,x in dense.items()),'shape debits')
    require('73 passed; 0 failed' in (path/'linalg.log').read_text(),'independent linalg tests')
    require('"entries": 100, "refused": 200' in (path/'installer20.log').read_text(),'launcher controls')
    workspace=(path/'workspace20.log').read_text()
    totals=re.findall(r'test result: ok[.] (\d+) passed; (\d+) failed; (\d+) ignored;',workspace)
    require([sum(map(int,column)) for column in zip(*totals)]==[3162,0,2]
            and 'unavailable_counter_is_rejected_before_selecting_rapl ... ok' in workspace
            and 'dense_budget::tests::oversized_dimensions_never_wrap ... ok' in workspace,
            'workspace regression')
    require('PASS 24 tight work limits' in (path/'boundaries20.log').read_text() and
            'jmax 0.1.33' in (path/'installer20.log').read_text(),'release rollback and frame controls')
    newer=(path/'workspace21.log').read_text()
    totals=re.findall(r'test result: ok[.] (\d+) passed; (\d+) failed; (\d+) ignored;',newer)
    require([sum(map(int,column)) for column in zip(*totals)]==[3163,0,2]
            and 'only_literal_three_becomes_a_cube ... ok' in newer,'cube workspace tests')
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
    queue=load(path/'workflows.json')
    archived=load(path.parent/'fair-rc18/workflows.json')
    require(set(queue)==set(archived) and all(
        len(v['lines'])==1 and v['sha256']==archived[k]['sha256'] and v['status']=='pending'
        for k,v in queue.items()),'pending workflows')
    review=load(path/'reviewed.json')
    has_device=(path/'cuda').is_dir()
    pending=sorted(k for k in queue if k!='cuda' or not has_device)
    require(review['total']==438 and review['covered']==438-len(pending) and
            review['pending']==pending and set(review['workflows'])==set(queue),'coverage')
    for k,row in queue.items():
        expected=row if k in pending else dict(row,status='replayed')
        require(review['workflows'][k]==expected,'review state')
    for k in ('cpu','metal'):
        require(review['reports'][k]['sha256']==digest(path.parent/'accelerators-0.1.0'/(k+'.json')),'native device')
    if has_device:
        require(review['reports']['cuda']['sha256']==digest(path/'cuda/result.json'),'CUDA replay')
    return evidence['tested']

"""Verify startup placement, live browser workers, manual and assistant resource evidence."""
import json
import re
import subprocess

ID = "startup-rc18"
PIN = "e4b7e0444c17f11bd540097b6e2befe3a782ee60f1d9dbd62a2fc2171c44350d"


def check(base, load, digest):
    def require(ok, reason):
        if not ok:
            raise ValueError("Startup session " + reason)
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
    prior = path.parent/'square-rc18'
    bounds = load(prior/'linux/bounds.json')
    native = load(prior/'linux/native.json')
    require(len(native)==124 and set(native)==set(bounds), 'references')
    manual = load(path/'linux/manual.json')
    require(manual['native']=='ce1285bad7e8ee89f3a6b24e6a1c52c3b0b4c1465b5b1348d8b9e42b6669cb65'
            and manual['published'] and len(manual['cases'])==141 and
            all(x['state']=='pass' and x['exit']==0 for x in manual['cases']), 'manual')
    queue = load(path/'workflows.json')
    archived = load(prior/'workflows.json')
    require(set(queue)=={'windows','cuda','wolfram','rf'} and all(
        len(v['lines'])==1 and v['sha256']==archived[k]['sha256'] and v['status']=='pending'
        for k,v in queue.items()),'pending workflows')

    def close(a,b):
        if isinstance(a,list):
            return isinstance(b,list) and len(a)==len(b) and all(close(x,y) for x,y in zip(a,b))
        return type(b) in (float,int) and math.isclose(a,b,abs_tol=1e-10,rel_tol=1e-10)

    runs = load(path/'worker-results.json')['runs']
    require(len(runs)==4 and {(r['tool'],r['width']) for r in runs}==
            {(tool,w) for tool in ('studio','notebook') for w in (390,1280)},'worker inventory')
    for run in runs:
        studio = run['tool']=='studio'
        require(not run['unsupported'] and set(run['records'])==set(native) and
                all(close(v,run['records'][k]) for k,v in native.items()), 'worker values')
        require(run['fresh'] and run['refusals']==2 and run['limit']==(1500000 if studio else 10000000)
                and run['sweep']==(8 if studio else None) and len(run['checks'])==2, 'worker limits')
    budgets = 'assistant-budgets.json'
    require(digest(path/'linux'/budgets)==digest(path/'linux2'/budgets),'assistant agreement')
    cases = load(path/'linux'/budgets)
    require(set(cases)==set(bounds) and all(
        c['reply']==bounds[k]['reply'] and set(c['limits'])==set(c['errors'])=={'work','depth','heap-bytes'}
        and all(n>1 for n in c['limits'].values()) and all(re.fullmatch('[a-f0-9]{64}',s) for s in c['errors'].values())
        for k,c in cases.items()), 'assistant budgets')
    frames = load(path/'linux2/frames.json')
    require(set(frames)==set(cases), 'frame inventory')
    for k,f in frames.items():
        limits = cases[k]['limits']
        require(f['reply']==bounds[k]['reply'] and
                set(f['exact'])==set(limits)|{'input-bytes','output-bytes'} and
                all(f['exact'][key]==value for key,value in limits.items()) and
                all(n>1 for n in f['exact'].values()) and
                f['refused']==sorted(mode+'/'+key for mode in ('batch','stream') for key in f['exact']),
                'recovery '+k)
    totals = load(path/'totals.json')
    require(set(totals)=={'original','confirm','fresh'}, 'studies')
    for study,summary in totals.items():
        exceptions = []
        for host in ('linux','linux2'):
            folder = path/host
            log = (folder/'launcher.log').read_text()
            require('Ran 8 tests' in log and 'restored 12 of 12' in log and 'OK' in log
                    and '"refused": 200' in log and '139810000.0' in log,'launch')
            hits = 0
            for cycle in range(3):
                tasks = load(folder/(study+str(cycle)+'.score.json'))
                require(set(tasks)=={'projection','delivery','harvest','variance'},'workloads')
                for name,task in tasks.items():
                    require(set(task)=={'direct','shared','pinned'} and task['shared']['narrowed']==0,'CPU masks')
                    ratios = task['shared']['ratios']
                    misses = [i+1 for i,x in enumerate(ratios) if x>1.30]
                    require(len(ratios)==9 and all(math.isfinite(r) and r>0 for r in ratios)
                            and task['shared']['missed']==misses,'window scores')
                    hits += 9-len(misses)
                    exceptions.extend([host,cycle+1,name,i] for i in misses)
            require(hits==summary['hosts'][host], 'host totals')
        require(exceptions==[m['window'] for m in summary['missed']] and
                summary['passed']==216-len(exceptions), 'all exceptions retained')
    return evidence['tested']

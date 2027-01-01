"""Check signed launcher, historical workflow and Linux timing receipts."""
import json
import re
import subprocess

ID = "replay-rc15"
PIN = "979821607c71cfacd26db8e57ecbf3e652cc8c32b0efb2026c33f76c8b85ad8f"


def check(base, load, digest):
    def require(ok, reason):
        if not ok:
            raise ValueError("Field replay " + reason)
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
        require(p.returncode == 0, "signature")
    import csv
    from statistics import median
    prior = path.parent/'release-rc15'
    def rows(root):
        with (root/'catalog.csv').open() as handle:
            return list(csv.DictReader(handle))
    original, current = rows(prior), rows(path)
    require(len(original) == len(current) == 438, "inventory")
    changed = []
    for old, new in zip(original, current):
        if old == new:
            continue
        require(old["evidence"] == "review" and new["evidence"] != "review" and
                {**old, "evidence": new["evidence"]} == new, "workflow identity")
        changed.append(new)
    require(len(changed) == 9 and sum(x["evidence"] == "review" for x in current) == 8, "coverage")
    linux = load(prior/'linux/equivalence.json')['engines']
    with (path/'manual.csv').open() as file:
        manual = list(csv.DictReader(file))
    from collections import Counter
    require(Counter(r['status'] for r in manual) ==
            {'matched':428, 'new-or-edited':2, 'removed-or-edited':2, 'review':8}, 'manual counts')
    archived = {(r['document'],r['block']):r for r in current}
    keys = [(r['document'],r['archive_block']) for r in manual if r['archive_block']]
    require(sorted(keys)==sorted(archived), 'archive reconciliation')
    for row in manual:
        if row['archive_block']:
            old = archived[row['document'],row['archive_block']]
            require(old['sha256']==row['sha256'] and
                    (old['evidence']=='review')==(row['status']=='review'), 'manual identity')
    edited = [(r['document'],r['sha256']) for r in manual if r['status']=='new-or-edited']
    for host in ('linux','linux2','mac'):
        activation = load(prior/host/'activation.json')
        require(edited == [('docs/src/install.md',p) for p in activation['blocks'][:2]], 'installation')
    report = load(path/'workflows/performance/report.json')
    require(report['passed'] and report['blocks']==220 and report['replies']==5500 and
            report['regressions']==[], 'performance')
    common = load(path/'workflows/common/summary.json')
    require(common['cases']==115 and len(common['versions'])==3 and
            all(common['matches'][name]==dict(matched=100,rejected=15)
                for name in ('next-native','next-browser')), 'common')
    archive = next(line.split()[0] for line in (prior/'SHA256SUMS').read_text().splitlines()
                   if line.endswith('x86_64-unknown-linux-gnu.tar'))
    for host in ('linux','linux2'):
        run = load(path/host/'launch.json')
        require(run['archive']==archive and run['binary']==linux[1] and
                run['rejected']==['work','missing','changed'], 'launcher inputs')
        for phase in ('normal','competition'):
            sample = run[phase]
            require((phase=='normal') == (sample['peer'] is None), 'peer')
            if phase=='competition':
                require(len(sample['affinity'])==2 and sample['peer'] in sample['affinity'], 'contention')
            series = sample['rows']
            require(len(series)==11 and all(r['chosen'] in [None,*sample['affinity']] and
                    min(r[k] for k in ('selection_ns','old','new','direct'))>0 for r in series), 'rows')
            require(median(r['new'] for r in series)<median(r['old'] for r in series), 'startup')
    for row in changed:
        parts = row['evidence'].split()
        require(parts[:2] == ['round50','replay'] and
                ('PASS ' + ' '.join(parts[3:]).split(' + ')[0]) in
                (path/'workflows'/(parts[2]+'.log')).read_text().splitlines(), 'workflow receipt')
    limits = {'cold_ns':1.25,'warm_ns':1.15,'tail_ns':1.30,'peak_kib':1.10}
    def metrics(record):
        rows = record['requests']
        warm = sorted(x[2] for x in rows[4:])
        require(len(warm)==21 and min(warm)>0, 'request count')
        return dict(cold_ns=rows[0][2],warm_ns=median(warm),tail_ns=warm[19],peak_kib=record['peak_kib'])
    def timing(file, engines):
        data = load(file)
        require(data['executables']==engines and len(data['samples'])==88, 'timing source')
        missed = []
        for task in ('harvest','projection','delivery','variance'):
            pairs = {(b['role'],b['round']):metrics(b) for b in data['samples'] if b['task']==task}
            for k, limit in limits.items():
                value = median(pairs['candidate',i][k]/pairs['baseline',i][k] for i in range(11))
                require(value == data['ratios'][task][k], 'timing replay')
                if value > limit:
                    missed.append([task,k])
        require(missed == data['failures'], 'timing failures')
        return missed
    for host in ('linux','linux2'):
        d = path/host
        counts = [len(timing(d/(stem+'.json'), linux)) for stem in ('current8','current9','interactive')]
        require(counts == [0,0,0], 'observed timing misses')
        require(len(load(d/'placement.json')['windows'])==4, 'placement')
        for stem in ('idle','pressure'):
            data = load(d/(stem+'.json'))
            require(data['cpu']==9 and data['engines']==linux, 'paired engines')
            for role in ('control','candidate'):
                pairs = data['series'][role]
                require(len(pairs)==55 and all(a>0 and b>0 for a,b in pairs), 'pairs')
                misses = sum(median(b/a for a,b in pairs[i:i+11])>1.30 for i in range(0,55,11))
                if role=='candidate':
                    require(misses==0, 'tail count')
    return evidence['tested']

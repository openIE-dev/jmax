"""Check signed release, historical workflow and Linux timing receipts."""
import json
import re
import subprocess

ID = "release-rc15"
PIN = "612bca5a13a572cca80f097fdb5b487c5ed97e3c92ecafa544558065ff98a0ce"


def check(base, load, digest):
    def require(ok, reason):
        if not ok:
            raise ValueError("Guard replay " + reason)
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
    prior = path.parent/'release-rc14'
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
    require(len(changed) == 18 and sum(x["evidence"] == "review" for x in current) == 17, "coverage")
    pins = {name: value for value, name in
            (line.split() for line in (path/'SHA256SUMS').read_text().splitlines())}
    require(len(pins) == 3 and pins['install.py'] == digest(source/'install.py'), 'installer')
    sig = subprocess.run(['ssh-keygen','-Y','verify','-f',path.parent/'notebook-rc2/allowed_signers',
                          '-I','jmax-build','-n','jmax-build','-s',path/'SHA256SUMS.sig'],
                         input=(path/'SHA256SUMS').read_bytes(),capture_output=True,timeout=10)
    require(sig.returncode == 0, 'release signature')
    linux = load(path/'linux/equivalence.json')['engines']
    require(linux[0] == load(prior/'linux/equivalence.json')['engines'][1] and
            linux[0] != linux[1], 'lineage')
    for row in changed:
        parts = row['evidence'].split()
        require(parts[:2] == ['rc15','replay'] and
                ('PASS ' + ' '.join(parts[3:]).split(' + ')[0]) in
                (path/'workflows'/(parts[2]+'.log')).read_text().splitlines(), 'workflow receipt')
    require('PASS julia' in (path/'workflows/sci110a.log').read_text().splitlines(), 'Julia')
    for name in ('linux','linux2','mac'):
        d = path/name
        eq = load(d/'equivalence.json')
        binary = eq['engines'][1]
        require(eq['cases'] == 96 and eq['modes'] == 3 and
                eq['work'] == {'127':2067,'128':2074,'129':2081,'8192':58528}
                and eq['sha256'] == load(path/'linux/equivalence.json')['sha256'], 'equivalence')
        require(name == 'mac' or eq['engines'] == linux, 'Linux rebuild')
        activation, cycle = load(d/'activation.json'), load(d/'cycle.json')
        require(activation['binary'] == binary and len(activation['blocks']) == 4 and
                activation['rollback'] == '0.1.33' and cycle['rejected'] == 5 and
                [x['version'] for x in cycle['steps']] == ['jmax 0.1.33','jmax 0.1.34-rc.15']*2
                and all(x['sha256']==binary for x in cycle['steps'][1::2]), 'activation')
        require(load(d/'guard.json') == dict(entries=100,refused=200,recovery=42,protocols=4,changed=True,address_cases=10), 'launcher')
        results = {p.stem: load(p) for p in (d/'results').glob('*.json')}
        require(len(results)==11 and all(r['binary']==binary for r in results.values()), 'suites')
        limits = results['entry']['checks']
        for key, code in zip(('WORK_LIMIT','DEPTH_LIMIT','HEAP_BYTES'),(78,79,80)):
            require(limits['JMAX_'+key]==dict(entries=100,exit=code,repeats=2), key)
        require(results['entry']['recovery']==42 and results['job']['direct']==99 and
                results['job']['limited']==dict.fromkeys(('direct','batch','stream'),[True,True,False]),'jobs')
        require(results['boundaries']['project_isolation'] and results['boundaries']['mcp_grants']
                and results['stream_grants']['denied']==8372 and results['stream_grants']['recovered']==92
                and results['protocol']['mcp_pings']==100 and results['protocol']['recovered'], 'permissions')
        require(results['payload']['denied_files']==100 and results['privacy']['private']==297
                and results['device_limits']['child_denied'], 'input handling')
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
        require(counts == ([0,0,0] if host=='linux' else [3,6,3]), 'observed timing misses')
        require(len(load(d/'placement.json')['windows'])==4, 'placement')
        for stem,expected in [('idle',2),('pressure',1)]:
            data = load(d/(stem+'.json'))
            require(data['cpu']==9 and data['engines']==linux, 'paired engines')
            for role in ('control','candidate'):
                pairs = data['series'][role]
                require(len(pairs)==55 and all(a>0 and b>0 for a,b in pairs), 'pairs')
                misses = sum(median(b/a for a,b in pairs[i:i+11])>1.30 for i in range(0,55,11))
                if role=='candidate':
                    require(misses==(expected if host=='linux2' else 0), 'tail count')
    return evidence['tested']

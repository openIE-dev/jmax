"""Check signed reference exports, workflow receipts and shared Linux sessions."""
import json
import re
import subprocess

ID = "session-rc15"
PIN = "629d3cb7bc5cd9f2c50eb7c7f1029219cafd9acbb15f857a3813e99be88ee194"


def check(base, load, digest):
    def require(ok, reason):
        if not ok:
            raise ValueError("Session replay " + reason)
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
    prior = path.parent/'replay-rc15'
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
    require(len(changed) == 4 and sum(x["evidence"] == "review" for x in current) == 4, "coverage")

    for row in changed:
        parts = row['evidence'].split()
        require(parts[:2] == ['round51','replay'] and
                ('PASS '+parts[3]) in (path/'workflows'/(parts[2]+'.log')).read_text().splitlines(),
                'workflow receipt')
    from collections import Counter
    with (path/'manual.csv').open() as stream:
        require(Counter(row['status'] for row in csv.DictReader(stream)) ==
                {'matched':432,'review':4,'new-or-edited':2,'removed-or-edited':2}, 'manual')
    import runpy
    study = path/'studies'
    # Both scripts are pinned in the verified manifest above.
    result = runpy.run_path(str(source/'rf.py'))['evaluate'](study)
    require(load(study/'tolerance.json') == result and
            'RF Toolbox' in (study/'rf-version.txt').read_text(), 'RF corners')
    compare = runpy.run_path(str(source/'feedback.py'))['compare_grid']
    answer = compare(study/'simulink.csv',(study/'sampled.csv').read_text(),
                     (study/'sampled-events.csv').read_text())
    require(answer['times']==241 and answer['samples']==49 and answer['events']==22 and
            answer['max_abs_error']<=1e-8 and 'Simulink 26.2' in
            (study/'simulink.csv.txt').read_text(), 'feedback')
    for host, expected in [('linux',3),('linux2',4)]:
        d=path/host
        checks=(d/'compare.log').read_text().splitlines()
        require(all(f'{name} 124 of 124 []' in checks for name in
                    ('MATLAB','Julia','R','Octave','native','browser')) and
                all('PASS '+x in checks for x in ('feedback','all-numeric','rf')), 'reference replay')
        guards=(d/'guard.log').read_text().splitlines()
        require(len(guards)==2, 'launcher modes')
        for mode,line in zip(('shared','pin'),guards):
            require(line.startswith('PASS '+mode+' ') and json.loads(line.split(' ',2)[2])==
                    dict(entries=100,refused=200,recovery=42,protocols=4,changed=True,address_cases=10),
                    'launcher controls')
        results=load(d/'timing.json')['shared']
        require(len(results)==4 and all(len(x['shared']['ratios'])==9 and
                x['shared']['first_ns'] < x['pinned']['first_ns'] for x in results.values()),
                'startup comparison')
        require(sum(len(x['shared']['missed']) for x in results.values())==expected,'timing failures')
    return evidence['tested']

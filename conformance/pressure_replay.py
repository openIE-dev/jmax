"""Check sustained Linux timing and per-notebook resource boundaries."""
import json
import re
import subprocess

ID = "pressure-rc16"
PIN = "015d686cb9a2fef8351564315da35fa9d12fc378e0fa25d38e430e05f4f33b8c"


def check(base, load, digest):
    def require(ok, reason):
        if not ok:
            raise ValueError("Pressure replay " + reason)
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
    rebuild=(path/'linux2/rebuild.log').read_text()
    require("ded3076e0713c0060e2f94ec5af741cfc7a1d5f4c40f568d0c5df0f67c206384" in rebuild and
            '1039 passed; 0 failed' in rebuild, 'independent build')
    for name in ('bounds.json','browser.json','native.json'):
        require(digest(path/'linux'/name)==digest(path/'linux2'/name),'two-host notebook '+name)
    tallies=dict(ordinary=0,queues=0,cycle=0,slice=0)
    for host in ('linux','linux2'):
        d=path/host
        values=load(d/'native.json')
        bounds=load(d/'bounds.json')
        require(set(values)==set(bounds)==set(load(d/'browser.json')) and len(values)==124,
                'notebook inventory')
        require(all(x['input_bytes']>1 and x['output_bytes']>1 and
                    re.fullmatch('[a-f0-9]{64}',x['reply']) for x in bounds.values()),'byte limits')
        log=(d/'boundaries.log').read_text().splitlines()
        require(all(f'{key} 124 of 124 []' in log for key in
                    ('native','browser','MATLAB','Octave','Julia','R')) and
                'PASS 124 exact input and output, one less, withheld grant, recovery' in log,'reference checks')
        require(json.loads(log[0].split(' ',2)[2])==dict(entries=100,refused=200,recovery=42,
                    protocols=4,changed=True,address_cases=10),'grant checks')
        for label in ('ordinary','queues','cycle0','cycle1','cycle2','slice0','slice1','slice2'):
            rows=load(d/(label+'.score.json'))
            require(set(rows)=={'delivery','variance','harvest','projection'},'task inventory')
            for task in rows.values():
                require(set(task)=={'shared','pinned','direct'},'timing controls')
                for entry in task.values():
                    ratios=entry['ratios']
                    require(len(ratios)==9 and all(r>0 for r in ratios) and
                            entry['missed']==[i+1 for i,r in enumerate(ratios) if r>1.30],
                            'paired p95')
                tallies[label.rstrip('012')]+=len(task['shared']['missed'])
    require(tallies==dict(ordinary=0,queues=1,cycle=4,slice=4),'retained misses')
    return evidence['tested']

"""Check sustained Linux timing and per-notebook resource boundaries."""
import json
import re
import subprocess

ID = "square-rc18"
PIN = "9be3f40b5d401ad2a3680be8af0d5e399fcd93a8c79d4b2772a92f77bc5c0929"


def check(base, load, digest):
    def require(ok, reason):
        if not ok:
            raise ValueError("Square session " + reason)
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
    binary='ce1285bad7e8ee89f3a6b24e6a1c52c3b0b4c1465b5b1348d8b9e42b6669cb65'
    for name in ('bounds.json','resources.json','browser.json','native.json','history.json','equivalence.json','assistant.json','assistant-notebooks.json','squares.json'):
        require(digest(path/'linux'/name)==digest(path/'linux2'/name),'two-host '+name)
    totals=load(path/'totals.json')
    studies=('original','confirm','fresh')
    tallies={prefix+study:0 for prefix in ('','free') for study in studies}
    require(set(totals)==set(tallies),'studies')
    queue=load(path/'workflows.json')
    require(set(queue)=={'windows','cuda','wolfram','rf'} and all(
            len(v['lines'])==1 and v['status']=='pending' for v in queue.values()),'pending workflows')
    for host in ('linux','linux2'):
        d=path/host
        history=load(d/'history.json')
        require(history['frames']==83 and history['modes']==3 and history['double_work']==22066,
                'session history')
        eq=load(d/'equivalence.json')
        require(eq['cases']==144 and eq['modes']==3 and eq['engines'][1]==binary,'numeric parity')
        require('jmax 0.1.33' in (d/'installer.log').read_text(),'stable rollback')
        require(len(list((d/'checks').glob('*.json')))==11,'runner inventory')
        values=load(d/'native.json')
        bounds=load(d/'bounds.json')
        require(set(values)==set(bounds)==set(load(d/'browser.json')) and len(values)==124,
                'notebook inventory')
        require(all(x['input_bytes']>1 and x['output_bytes']>1 and
                    re.fullmatch('[a-f0-9]{64}',x['reply']) for x in bounds.values()),'byte limits')
        resources=load(d/'resources.json')
        require(set(resources)==set(bounds) and all(
                item['input-bytes']==bounds[name]['input_bytes'] and
                item['output-bytes']==bounds[name]['output_bytes'] and
                all(item[key]>1 for key in ('work','depth','heap-bytes'))
                for name,item in resources.items()),'combined limits')
        build=(d/'rebuild.log').read_text()
        require(binary in build and '1041 passed; 0 failed' in build,'matching rebuild')
        square=load(d/'squares.json')
        require(square['groups']==len(square['rows'])==72 and square['paths']==3 and
                square['max_ulp']<=1 and square['changed']==0,'numeric squares')
        helper=load(d/'assistant.json')
        notebooks=load(d/'assistant-notebooks.json')
        require(set(helper['cases'])==set(notebooks)==set(bounds) and
                sum(v['ok'] for v in helper['cases'].values())==99,'assistant coverage')
        require(set(helper['limits'])=={'127','128','129','2048','16384'} and
                all(set(v)=={'--work','--depth','--heap-bytes'} and min(v.values())>1
                    for v in helper['limits'].values()),'assistant limits')
        require(all(v['reply']==bounds[k]['reply'] and v['denied']=='tool not available' and
                    v['withheld']=='input unavailable: use an approved --read basename'
                    for k,v in notebooks.items()),'assistant grants')
        log=(d/'boundaries.log').read_text().splitlines()
        require(all(f'{key} 124 of 124 []' in log for key in
                    ('native','browser','MATLAB','Octave','Julia','R')) and
                'PASS 124 exact input and output, one less, withheld grant, recovery' in log,'reference checks')
        require(json.loads(log[0].split(' ',2)[2])==dict(entries=100,refused=200,recovery=42,
                    protocols=4,changed=True,address_cases=10),'grant checks')
        for prefix,target in (('',d),('free',d/'free')):
            for label in [f'{study}{i}' for study in studies for i in range(3)]:
                rows=load(target/(label+'.score.json'))
                require(set(rows)=={'delivery','variance','harvest','projection'},'task inventory')
                for task in rows.values():
                    require(set(task)=={'shared','pinned','direct'},'timing controls')
                    for entry in task.values():
                        ratios=entry['ratios']
                        require(len(ratios)==9 and all(r>0 for r in ratios) and
                                entry['missed']==[i+1 for i,r in enumerate(ratios) if r>1.30],
                                'paired p95')
                    tallies[prefix+label.rstrip('012')]+=len(task['shared']['missed'])
    require(tallies=={s:216-totals[s]['passed'] for s in tallies},'all latency failures retained')
    return evidence['tested']

"""Advance only pinned, reviewed blocks with named replay receipts."""
import csv, hashlib, re
from pathlib import Path
root = Path(__file__).resolve().parents[3]
base = root/'conformance/evidence'
dest = base/'release-rc14'
with (base/'browser-rc13/catalog.csv').open() as file:
    rows = list(csv.DictReader(file))
docs = 'docs/src/reference/'
dev = 'examples/conformance/development/'
pairs = {}
def record(run, name, *locations):
    assert 'PASS '+name in (dest/'workflows'/f'{run}.log').read_text().splitlines()
    for doc, blocks in locations:
        if not doc.endswith('.md'):
            doc += '/README.md'
        for index in blocks:
            pairs[doc, str(index)] = run+' '+name

record('refs90f','models',('examples/learning',[1]))
record('refs90f','sklearn',('examples/learning',[2]))
record('refs90f','modem',('examples/modem',[2]))
record('refs90m','solar',('examples/solar',[1]))
for name in ('neural','conditional','interchange'):
    record('refs90f',name,(dev+name,[1]))
record('legacy90f','SDK',(docs+'interop.md',[1,2]),('examples/interop',[1,2]))
record('legacy90f','iteration',(docs+'iteration.md',[6]))
record('legacy90f','inference',(dev+'inference',[1]))
record('methods90m','Julia 1.13.5 typed dispatch 72 exact results across two declaration orders, missing and ambiguous calls rejected',(dev+'README.md',[2]))
record('pkgs90f','packages-lock-bundle',('examples/packages',[1,2]),(docs+'packages.md',[1]))
record('pkgs90f','packages-local',('examples/packages',[3]))
record('pkgs90f','offline',('examples/packages',[4]))
record('pkgs90f','composition',('examples/composition',[1]),(docs+'composition.md',[1]))
for block, name in enumerate(['qualification','sweeps','migration'],1):
    record('study90f',name,('docs/src/qualification.md',[block]),('examples/qualification',[block]))
record('proof91f','tutorial',(dev+'certified',[2,3,4]))
record('proof91f','window',('examples/conformance/window-v1',[1]))
for name,dir,block in [('debugger','debugger',1),('editor','project-editor',1),('million','million',1),('fields','fields',4),('assistant','assistant',2)]:
    record('web90f',name,(dev+dir,[block]))
record('web90f','diagram',('examples/diagram',[1]))
record('web90f','iq',('examples/iq',[1]))
record('web90f','inventory',('examples/conformance/inventory-v1',[1]))
record('figures90f','figures',(dev+'million',[2]))
record('station90f','stations',(dev+'stations',[1]))
record('stream90f','streaming',(dev+'streaming',[1]))
record('int90f','integrals',('examples/integrals',[2]))
record('project90f','projects',(docs+'projects.md',[1]))
record('project90f','image',(docs+'projects.md',[2]))
record('project90f','container',(docs+'projects.md',[3]))
record('project90f','restore',('examples/conformance/continuity-rc5/START.md',[1,2,3]))
record('project90f','test_offline',('examples/conformance/continuity-rc5',[2]))
record('data92m','datasets',(dev+'datasets',[1]))
record('stable90m','stable',('docs/src/install.md',[10]))
record('stable90m','gpu',(dev+'accelerators',[2]))
record('deb90f','deb',('docs/src/install.md',[9]))
record('deb90f','pivot',('examples/stations',[1]),(docs+'parity.md',[2]))
record('deb90f','offline-linux',('examples/conformance/offline-linux',[2]))
record('ns90f','namespace',('examples/conformance/offline-linux',[1]))
record('web90f','fields',(dev+'fields',[1]))
record('marker90f','marker [30,30,14,12,12,30]',(dev+'history',[1]))
count = len(pairs)
for row in rows:
    key = row['document'],row['block']
    if key not in pairs:
        continue
    text = (root/key[0]).read_text()
    forms = list(re.finditer(r"^ {0,3}(\x60{3,}|~{3,})([^\n]*)\n(.*?)^ {0,3}\1[ \t]*$", text, re.M|re.S))
    assert row['evidence']=='review' and hashlib.sha256(forms[int(key[1])-1][3].encode()).hexdigest()==row['sha256'],key
    row['evidence'] = 'rc14 replay '+pairs.pop(key)
assert not pairs and __debug__ and len(rows)==438
with (dest/'catalog.csv').open('w') as file:
    writer = csv.DictWriter(file,fieldnames=rows[0].keys(),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
print('PASS',count,'verified,',sum(r['evidence']=='review' for r in rows),'remain')

"""Advance only pinned, reviewed blocks with named replay receipts."""
import csv, hashlib, re
from pathlib import Path
root = Path(__file__).resolve().parents[3]
base = root/'conformance/evidence'
dest = base/'release-rc15'
with (base/'release-rc14/catalog.csv').open() as file:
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

record('sci110f','stats',('examples/conformance',[1]))
record('r110f','regression',('examples/conformance',[2]))
record('other110f','proof',('examples/conformance',[5]))
record('other110f','distros',('examples/conformance',[6]))
record('comp110a','composition',('examples/composition',[2]),(docs+'composition.md',[2]))
record('site110f','GIS',(dev+'site',[3]))
record('terrain111l','terrain https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/historical/n36w083/USGS_13_n36w083_20220512.tif',(dev+'site',[4]))
record('prj111f','projects',('examples/conformance/continuity-rc5',[1]))
record('rec110f','recovery',('examples/conformance/recovery-rc2',[1]))
for n in range(28,32):
    doc = 'examples/neural' + ('' if n==28 else f'_0{n}')
    record('gpu110l',f'hardware-{n}',(doc,[1]))
    record('gpu110l',f'neural-{n}',(doc,[2]))
assert 'PASS julia' in (dest/'workflows/sci110a.log').read_text().splitlines()
pairs['examples/conformance/README.md','1'] += ' + sci110a julia'
count = len(pairs)
for row in rows:
    key = row['document'],row['block']
    if key not in pairs:
        continue
    text = (root/key[0]).read_text()
    forms = list(re.finditer(r"^ {0,3}(\x60{3,}|~{3,})([^\n]*)\n(.*?)^ {0,3}\1[ \t]*$", text, re.M|re.S))
    assert row['evidence']=='review' and hashlib.sha256(forms[int(key[1])-1][3].encode()).hexdigest()==row['sha256'],key
    row['evidence'] = 'rc15 replay '+pairs.pop(key)
assert not pairs and __debug__ and len(rows)==438
with (dest/'catalog.csv').open('w') as file:
    writer = csv.DictWriter(file,fieldnames=rows[0].keys(),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
print('PASS',count,'verified,',sum(r['evidence']=='review' for r in rows),'remain')

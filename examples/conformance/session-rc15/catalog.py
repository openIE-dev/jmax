"""Advance only pinned, reviewed blocks with named replay receipts."""
import csv, hashlib, re
from pathlib import Path
root = Path(__file__).resolve().parents[3]
base = root/'conformance/evidence'
dest = base/'session-rc15'
with (base/'replay-rc15/catalog.csv').open() as file:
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

record('brew','homebrew',('README.md',[1]))
record('diagram','static-diagram',('docs/src/design/ecosystem.md',[1]))
record('study','numeric-and-cohorts',('examples/conformance/survival-v1',[1]))
record('study','feedback',('examples/hybrid',[3]))
count = len(pairs)
for row in rows:
    key = row['document'],row['block']
    if key not in pairs:
        continue
    text = (root/key[0]).read_text()
    forms = list(re.finditer(r"^ {0,3}(\x60{3,}|~{3,})([^\n]*)\n(.*?)^ {0,3}\1[ \t]*$", text, re.M|re.S))
    assert row['evidence']=='review' and hashlib.sha256(forms[int(key[1])-1][3].encode()).hexdigest()==row['sha256'],key
    row['evidence'] = 'round51 replay '+pairs.pop(key)
assert not pairs and __debug__ and len(rows)==438
with (dest/'catalog.csv').open('w') as file:
    writer = csv.DictWriter(file,fieldnames=rows[0].keys(),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
print('PASS',count,'verified,',sum(r['evidence']=='review' for r in rows),'remain')

"""Reconcile current documents to the frozen inventory without reusing a receipt twice."""
import csv
import hashlib
import re
from collections import Counter, defaultdict, deque
from pathlib import Path

root = Path(__file__).resolve().parents[3]
dest = root/'conformance/evidence/session-rc15'
with (dest/'catalog.csv').open() as stream:
    archive = list(csv.DictReader(stream))
unused = defaultdict(deque)
for row in archive:
    unused[row['document'],row['sha256']].append(row)
files = ({root/x['document'] for x in archive} | {root/'README.md'}
         | set((root/'docs/src').rglob('*.md')) | set((root/'examples').rglob('README.md')))
pattern = re.compile(r"^ {0,3}(`{3,}|~{3,})([^\n]*)\n(.*?)^ {0,3}\1[ \t]*$", re.M|re.S)
records = []
for path in sorted(files):
    if not path.is_file():
        continue
    doc = str(path.relative_to(root))
    for index, block in enumerate(pattern.finditer(path.read_text()),1):
        sha = hashlib.sha256(block[3].encode()).hexdigest()
        old = unused[doc,sha].popleft() if unused[doc,sha] else None
        status = ('review' if old['evidence']=='review' else 'matched') if old else 'new-or-edited'
        records.append((doc,index,old['block'] if old else '',sha,status))
for group in unused.values():
    records.extend((r['document'],'',r['block'],r['sha256'],'removed-or-edited') for r in group)
with (Path('manual-current.csv')).open('w') as stream:
    writer = csv.writer(stream,lineterminator='\n')
    writer.writerow(['document','current_block','archive_block','sha256','status'])
    writer.writerows(records)
print(Counter(r[-1] for r in records))

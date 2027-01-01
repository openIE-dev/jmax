"""Bind the four outstanding archived blocks to current documentation and optional receipts."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import sys

here=Path(__file__).resolve().parent
root=here.parents[2]
sys.path.insert(0,str(here.parent/'pressure-rc16'))
from review import review
docs={'windows':'docs/src/install.md',
      'cuda':'examples/conformance/development/accelerators/README.md',
      'wolfram':'examples/conformance/development/conditional/README.md',
      'rf':'examples/conformance/rf-window-v1/README.md'}
pattern=re.compile(r"^ {0,3}(`{3,}|~{3,})([^\n]*)\n(.*?)^ {0,3}\1[ \t]*$",re.M|re.S)


def inventory(repo):
    with (repo/'conformance/evidence/session-rc15/catalog.csv').open() as f:
        pending=[r for r in csv.DictReader(f) if r['evidence']=='review']
    if len(pending)!=4 or set(r['document'] for r in pending)!=set(docs.values()):
        raise ValueError('Reconcile the workflow list with the archived catalog')
    status={}
    for kind,doc in docs.items():
        row=next(r for r in pending if r['document']==doc)
        text=(repo/doc).read_text()
        lines=[text.count('\n',0,m.start())+1 for m in pattern.finditer(text)
               if hashlib.sha256(m[3].encode()).hexdigest()==row['sha256']]
        status[kind]=dict(document=doc,archived=int(row['block']),sha256=row['sha256'],
                          lines=lines,status='pending' if len(lines)==1 else 'document changed')
    return status


def inspect(repo, receipts):
    results=inventory(repo)
    for kind,files in receipts.items():
        row=results[kind]
        if row['status']!='pending':
            raise ValueError('Review the document before matching a receipt')
        proof=review(Path(files[0]),list(map(Path,files[1:])))
        if proof['workflow']!=kind:
            raise ValueError('Receipt belongs to another workflow')
        row.update(status='awaiting independent review',result=proof['checked'])
    return results


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for kind,n in dict(windows=1,cuda=2,wolfram=1,rf=3).items():
        parser.add_argument('--'+kind,nargs=n,metavar='PATH')
    parser.add_argument('--require-all',action='store_true')
    args=parser.parse_args()
    current=inspect(root,{k:getattr(args,k) for k in docs if getattr(args,k)})
    print(json.dumps(current,indent=2))
    if any(r['status']=='document changed' or (args.require_all and r['status']=='pending')
           for r in current.values()):
        raise SystemExit(1)

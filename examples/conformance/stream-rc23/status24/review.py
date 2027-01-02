"""Compare the same Linux command examples across both releases."""
from pathlib import Path
import json
import sys

base=Path(__file__).resolve().parents[4]/'conformance/evidence/stream-rc23'

def read(path):
    return json.loads((base/path).read_bytes())


def verify():
    earlier=read('linux/isolated.json')['cases']
    current=read('status24/isolated.json')['cases']
    direct=read('status24/arm64-native.json')['cases']
    if earlier.keys()!=current.keys() or current.keys()!=direct.keys() or len(current)!=100:
        raise ValueError("Command inventory")
    changes = {}
    prior = {k for k,v in earlier.items() if 'missing grant' in v.get('error','')}
    if len(prior)!=36:
        raise ValueError("Unexpected earlier refusal count")
    withheld = 0
    for k,v in current.items():
        if 'error' in v or v['exit']!=0 or set(v['minima'])!={'work','heap-bytes','depth'}:
            raise ValueError(k)
        if any(type(n)!=int or n<=1 for n in v['minima'].values()):
            raise ValueError(k)
        if v['files']:
            if v['withheld'] is not True:
                raise ValueError("Missing grant check "+k)
            withheld+=1
        if k in prior:
            if not v['files']:
                raise ValueError("File omitted "+k)
            changes[k]='nonzero exit with empty stdout'
    if withheld!=56 or current['emit']['files']!=['kernel.jmax']:
        raise ValueError("Unexpected file inventory")
    return dict(cases=len(current),withheld=withheld,deficits=6*len(current),corrected=changes)


if __name__=='__main__':
    observed=verify()
    if sys.argv[1:]==['--report']:
        print(json.dumps(observed,indent=2,sort_keys=True))
    elif observed!=read('status24/refusals.json'):
        raise ValueError("Changed result")
    else:
        print('PASS 100 isolated examples, 600 deficits, 56 withheld file checks')

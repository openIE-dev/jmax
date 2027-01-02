"""Compare all observed numerical values directly to the four original tables."""
import hashlib
import json
from pathlib import Path
import sys

here=Path(__file__).resolve().parent
base=here.parents[2]/'conformance/evidence'
study=base/'typed-rc25'
sys.path.insert(0,str(here.parent/'survival-v1'))
from verify import read_table, error, cases


def read(path):
    return json.loads(path.read_bytes())


def report():
    sources={}
    for name,path in [('windows-x86-64',study/'windows/native-report.json'),
                      ('linux-arm64',study/'arm64/native-report.json'),
                      ('mac-arm64',study/'mac-arm64/native-report.json'),
                      ('linux-x86-64',base/'typed-rc25/linux/native-report.json')]:
        raw=read(path)['answers']
        if raw.keys()!=cases.keys():
            raise ValueError(name)
        sources[name]={}
        for key,item in cases.items():
            frame=(json.dumps(dict(op='replace',source=item['input']),separators=(',',':'))+'\n').encode()
            if not raw[key]['ok'] or raw[key]['input']!=hashlib.sha256(frame).hexdigest():
                raise ValueError((name,key))
            sources[name][key]=raw[key]['value']
    for row in read(study/'worker-results.json')['runs']:
        name=f"{row['tool']}-{row['width']}"
        if name in sources or row['records'].keys()!=cases.keys():
            raise ValueError(name)
        sources[name]=row['records']
    if set(sources)!={'windows-x86-64','mac-arm64','linux-arm64','linux-x86-64','notebook-390','notebook-1280','studio-390','studio-1280'}:
        raise ValueError('Coverage')
    engines={}
    for engine in ['julia','matlab','octave','r']:
        raw=(base/'session-rc15/studies'/(engine+'.txt')).read_bytes()
        lines=raw.decode().splitlines()
        controls=read_table(lines)
        if controls.keys()!=cases.keys():
            raise ValueError(engine)
        rows={}
        for name,data in sources.items():
            differences={}
            for key,case in sorted(cases.items()):
                tolerance=case.get('atol',1e-12)
                difference=error(data[key],controls[key])
                if max(difference,error(controls[key],case['expected']),error(data[key],case['expected']))>tolerance:
                    raise ValueError((engine,name,key,difference,tolerance))
                differences[key]=difference
            rows[name]=differences
        engines[engine]=dict(version=lines[0],sha256=hashlib.sha256(raw).hexdigest(),absolute_errors=rows)
    return engines


if __name__=='__main__':
    result=report()
    if sys.argv[1:]==['--report']:
        print(json.dumps(result,sort_keys=True,indent=2,allow_nan=False))
    elif result!=read(study/'reference-grid.json'):
        raise ValueError('Reference grid changed')
    else:
        print('PASS 8 observed runs x 4 reference exports x 124 numerical cases')

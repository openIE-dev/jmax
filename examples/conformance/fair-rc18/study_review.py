"""Private numerical review of an already reviewed submission, with no acceptance credit."""
import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile

here=Path(__file__).resolve().parent
source=here.parent/'sessions-v1'


def reference(kind):
    if kind=='engineer':
        sys.path.insert(0,str(here.parent/'engineer-v1'))
        from review import reference as design
        return list(map(float,design()))
    if kind!='scientist':
        raise ValueError('Choose scientist or engineer.')
    with (source/'scientist/readings.csv').open(newline='') as f:
        rows=list(csv.DictReader(f))
    groups=[[float(r['energy_j']) for r in rows if r['mode']==mode and r['quality']=='valid']
            for mode in ('standard','economy')]
    values=[x for g in groups for x in (len(g),statistics.mean(g),statistics.stdev(g))]
    return values+[100*(values[4]-values[1])/values[1]]


def replay(kind,book):
    if not book.is_file() or book.is_symlink():
        raise ValueError('Select a regular notebook.')
    with book.open('rb') as f:
        raw=f.read(1500001)
    if not 0<len(raw)<=1500000:
        raise ValueError('Review supports up to 1,500,000 input bytes.')
    report={'study':kind,'input_sha256':hashlib.sha256(raw).hexdigest(),
            'review':'independent review required','numeric_match':False}
    with tempfile.TemporaryDirectory() as folder:
        leaf='study.jmnb'
        (Path(folder)/leaf).write_bytes(raw)
        process=subprocess.run([sys.executable,'-I',str(here/'fair18.py'),'--input',leaf,
            '--input-bytes',str(len(raw)),'--output-bytes','1048576','--address-bytes','536870912',
            '--','notebook',leaf,'--fresh','--json'],cwd=folder,
            env=dict(HOME=str(Path.home()),PATH='',LANG='C'),stdin=subprocess.DEVNULL,
            capture_output=True,timeout=60)
    # Never echo notebook text, exception details, file paths or interpreter output.
    if process.returncode or process.stderr:
        return report|{'status':'execution refused or failed'}
    try:
        replies=[json.loads(line) for line in process.stdout.splitlines()]
        if not replies or not all(x.get('ok') is True for x in replies):
            return report|{'status':'unsuccessful cell'}
        answer=replies[-1]['result']
        results=answer['numeric']
        expected=reference(kind)
        if answer.get('truncated') or type(results)!=list or len(results)!=len(expected):
            return report|{'status':'unexpected result shape'}
        differences=[i for i,(x,y) in enumerate(zip(results,expected),1)
                     if type(x) not in (int,float) or not math.isfinite(x) or
                     not math.isclose(x,y,rel_tol=1e-9,abs_tol=1e-10 if kind=='engineer' else 1e-9)]
        return report|{'status':'compared','positions':len(expected),'mismatch':differences,
                       'numeric_match':not differences}
    except (ValueError,KeyError,AttributeError,TypeError,OverflowError,RecursionError):
        return report|{'status':'invalid response'}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('study',choices=['scientist','engineer'])
    parser.add_argument('book',type=Path)
    args=parser.parse_args()
    try:
        result=replay(args.study,args.book)
    except (OSError,ValueError,subprocess.TimeoutExpired):
        raise SystemExit('Check the input, the installed preview and the time limit.')
    print(json.dumps(result,indent=2))
    raise SystemExit(0 if result['numeric_match'] else 1)

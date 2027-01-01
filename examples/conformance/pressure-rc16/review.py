"""Recheck new workflow receipts offline. No program from a submitted folder is executed."""
from datetime import datetime
import hashlib
import json
from pathlib import Path
import subprocess
import sys

BASE=Path(__file__).resolve().parent.parent
DEV=BASE/'development'
EVIDENCE=BASE.parents[1]/'conformance/evidence'
WIN='jmax-0.1.33-x86_64-pc-windows-msvc'
ZIP='c40610fd139ee44c28d1810edee8edbf6ced7847ecb644b16af75172bf17a8e3'
EXE='0bdace82c353cf9340c131ce9c8c22bd3a33f3c316f7c7945b67dd849fd29179'


def digest(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def require(ok,reason):
    if not ok:
        raise ValueError(reason)


def decode(data):
    def unique(items):
        require(len(dict(items))==len(items),'duplicate field')
        return dict(items)
    return json.loads(data,object_pairs_hook=unique,parse_constant=lambda _:require(False,'nonfinite'))


def review(folder, sources):
    receipt=decode((folder/'receipt.json').read_bytes())
    kind=receipt['workflow']
    require(kind in ('rf','windows','cuda','wolfram'),'workflow')
    require(receipt['status']=='requires independent review','review status')
    require(datetime.fromisoformat(receipt['utc']).utcoffset() is not None,'collection timestamp')
    require(receipt['system'] and receipt['architecture'],'platform')
    name='wolfram-results.json' if kind=='wolfram' else 'result.json'
    path=folder/name
    require(receipt['file']==name and digest(path)==receipt['sha256'],'result checksum')
    require(len(sources)==dict(rf=2,cuda=1,windows=0,wolfram=0)[kind],'inputs')
    require(receipt['inputs']==[digest(p) for p in sources],'input checksum')
    report=decode(path.read_bytes())
    if kind=='windows':
        require(receipt['system']=='Windows' and receipt['architecture'].lower() in ('amd64','x86_64'),'Windows x64')
        require(report['version']=='jmax 0.1.33' and report['os'],'Windows version')
        require(report['archive'].lower()==digest(folder/(WIN+'.zip'))==ZIP,'archive')
        require(report['binary'].lower()==digest(folder/WIN/'jmax.exe')==EXE,'executable')
    elif kind=='rf':
        p=subprocess.run([sys.executable,'-I',BASE/'rf-window-v1/compare.py','--traces',*sources],
                         check=True,stdout=subprocess.PIPE,timeout=120)
        require(decode(p.stdout)==report,'residuals')
        require({r['point'][0] for r in report}=={'s11_abs','power_dbm'},'instrument coverage')
    elif kind=='cuda':
        previous=decode((EVIDENCE/'accelerators-0.1.0/cuda.json').read_bytes())
        require([receipt['system'],receipt['architecture']]==previous['platform']==report['platform'],'device')
        require(previous['binary']==report['binary']==receipt['inputs'][0],'binary')
        require(set(report['engines'])=={'cpu','cuda'} and report['automatic']=='cuda','backends')
        subprocess.run([sys.executable,'-I',DEV/'accelerators/check.py',path],check=True,timeout=120)
    else:
        subprocess.run([sys.executable,'-I',DEV/'conditional/check_wolfram.py',path],check=True,timeout=120)
    return {'workflow':kind,'checked':receipt['sha256'],'provenance':'independent review required'}


if __name__=='__main__':
    print(json.dumps(review(Path(sys.argv[1]),list(map(Path,sys.argv[2:])))))

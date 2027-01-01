"""Run a pending workflow in a new private folder. Never issue acceptance credit."""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys

HERE = Path(__file__).resolve().parent
EXAMPLES = HERE.parent
DEV = EXAMPLES/'development'
EVIDENCE = EXAMPLES.parents[1]/'conformance/evidence'


def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def run(out, *args):
    subprocess.run(args, cwd=out, timeout=900, check=True)


def collect(kind, out, paths):
    out = out.resolve()
    if len(paths) != {'windows':0, 'wolfram':0, 'cuda':1, 'rf':2}[kind]:
        raise ValueError('Check the number of inputs for '+kind)
    paths = [p.resolve(strict=True) for p in paths]
    if kind == 'windows' and platform.system() != 'Windows':
        raise ValueError('Requires native Windows')
    if kind == 'cuda':
        expected = json.loads((EVIDENCE/'accelerators-0.1.0/cuda.json').read_text())
        if sha(paths[0]) != expected['binary']:
            raise ValueError('Use the archived SM 110 build')
    out.mkdir(mode=0o700)
    result = out/'result.json'
    sources = [sha(p) for p in paths]
    if kind == 'windows':
        run(out, 'powershell.exe','-NoProfile','-NonInteractive','-File', HERE/'windows.ps1')
    elif kind == 'wolfram':
        tool = DEV/'conditional'
        run(out,'wolframscript','-file',tool/'pulse.wls')
        result = out/'wolfram-results.json'
        run(out,sys.executable,'-I',tool/'check_wolfram.py',result)
    elif kind == 'cuda':
        tool = DEV/'accelerators'
        run(out,sys.executable,'-B',tool/'native.py',paths[0],'cuda',result)
        run(out,sys.executable,'-B',tool/'check.py',result)
        report = json.loads(result.read_text())
        if any(report[k]!=expected[k] for k in ('binary','platform','automatic')) or 'cuda' not in report['engines']:
            raise ValueError('Unexpected GPU platform or fallback')
    else:
        with result.open('xb') as stream:
            subprocess.run([sys.executable,'-I',EXAMPLES/'rf-window-v1/compare.py','--traces',*paths],
                           cwd=out,stdout=stream,timeout=120,check=True)
        rows = json.loads(result.read_text())
        if {row['point'][0] for row in rows} != {'s11_abs','power_dbm'}:
            raise ValueError('Provide both calibrated S11 and spectrum readings')
    if sources != [sha(p) for p in paths]:
        raise ValueError('Input changed during collection')
    record = dict(workflow=kind, system=platform.system(), architecture=platform.machine(),
                  utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), inputs=sources,
                  file=result.name, sha256=sha(result), status='requires independent review')
    with (out/'receipt.json').open('x') as stream:
        json.dump(record,stream,indent=2)
    return record


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('kind', choices=['windows','wolfram','cuda','rf'])
    parser.add_argument('output', type=Path)
    parser.add_argument('inputs', type=Path, nargs='*')
    args=parser.parse_args()
    print(json.dumps(collect(args.kind,args.output,args.inputs)))

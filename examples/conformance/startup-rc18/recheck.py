"""Recompute every score and, on request, require all 648 comparisons."""
import argparse
import gzip
import json
from pathlib import Path
from score import score, SPEC
from diagnose import hosts, studies, report

root = Path(__file__).resolve().parents[3]
base = root/'conformance/evidence/startup-rc18'


def recheck():
    if not __debug__ or SPEC['max_ratio']['tail_ns'] != 1.30:
        raise ValueError('Use the published thresholds and enable assertions')
    for host in hosts:
        target = base/host
        for study in studies:
            for cycle in range(3):
                label = study+str(cycle)
                with gzip.open(target/(label+'.json.gz'),'rt') as f:
                    packet = json.load(f)
                assert packet['study']==study and packet['policy']=='continuous' and packet['cycle']==cycle
                if study=='fresh':
                    for task in SPEC['workloads']:
                        edits = [e[0] for row in packet['records']
                                 if row['task']==task and row['mode']=='shared'
                                 for window in row['samples'] for e in window]
                        assert len(set(edits))==11*9*25
                observed = score(packet)
                assert observed==json.loads((target/(label+'.score.json')).read_text())
                print(host,label,[(task,row['shared']['missed']) for task,row in observed.items()
                                  if row['shared']['missed']])
    result = report()
    assert result==json.loads((base/'totals.json').read_text())
    print('PASS 18 timing packets and all old and new exceptions accounted for')
    return result


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--require-all',action='store_true')
    args = parser.parse_args()
    totals = recheck()
    for name,row in totals.items():
        print(name, str(row['passed'])+'/216')
    if args.require_all and any(row['passed']!=216 for row in totals.values()):
        raise SystemExit('Sustained latency remains outside the target')

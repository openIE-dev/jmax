"""Reconcile archived source identities with separately reviewed device reports."""
from datetime import datetime, timezone
import argparse, hashlib, json, subprocess, sys
from pathlib import Path

here=Path(__file__).resolve().parent
base=here.parents[2]/'conformance/evidence'
current=base/'paired-rc19'
archive=base/'accelerators-0.1.0'
if not __debug__:
    raise RuntimeError('Enable assertions')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def devices():
    cpu=archive/'cpu.json'
    metal=current/'metal.json'
    proof=(base/'session-rc15/workflows/cpu.log').read_text()
    assert 'PASS binary cpu '+load(cpu)['binary'] in proof and 'PASS device cpu exact True' in proof
    assert metal.read_bytes()==(archive/'metal.json').read_bytes()
    check=here.parent/'development/accelerators/check.py'
    paths=[cpu,metal]
    results=dict(cpu=dict(sha256=sha(cpu),source='session-rc15'),
                 metal=dict(sha256=sha(metal),source='paired-rc19'))
    if (current/'cuda').exists():
        receipt=load(current/'cuda/receipt.json')
        raw=current/'cuda/result.json'
        report=load(raw)
        original=load(archive/'cuda.json')
        assert receipt['workflow']=='cuda' and receipt['file']==raw.name
        assert receipt['status']=='requires independent review'
        assert receipt['sha256']==sha(raw)
        assert receipt['inputs']==[report['binary']]==[original['binary']]
        assert [receipt['system'],receipt['architecture']]==report['platform']==['Linux','aarch64']
        when=datetime.fromisoformat(receipt['utc'])
        assert when.tzinfo is not None and when>=datetime(2027,1,1,tzinfo=timezone.utc)
        assert report['automatic']=='cuda' and set(report['engines'])=={'cpu','cuda'}
        for backend in ['cpu','cuda']:
            for seed in ('719','20261215'):
                actual=report['engines'][backend][seed]['report']['execution']
                expected=original['engines'][backend][seed]['report']['execution']
                assert actual==expected
        results['cuda']=dict(sha256=sha(raw),utc=receipt['utc'],exact=report==original,source='paired-rc19')
        paths.append(raw)
    subprocess.run([sys.executable,'-I',check,*paths],stdout=subprocess.PIPE,check=True,timeout=120)
    return results


def status():
    queue=load(current/'workflows.json')
    assert set(queue)=={'cuda','rf','windows','wolfram'}
    for k,prev in load(base/'fair-rc18/workflows.json').items():
        now=queue[k]
        assert {**prev,'lines':now['lines']}==now and len(now['lines'])==1
    reports=devices()
    if 'cuda' in reports:
        queue['cuda']['status']='replayed'
    pending=[name for name in sorted(queue) if queue[name]['status']=='pending']
    return dict(total=438,covered=438-len(pending),pending=pending,reports=reports,workflows=queue)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report',action='store_true')
    parser.add_argument('--require-all',action='store_true')
    args=parser.parse_args()
    result=status()
    if args.report:
        print(json.dumps(result,indent=2))
    else:
        assert result==load(current/'reviewed.json')
        print('Archived blocks covered',result['covered'],'of',result['total'],'pending',result['pending'])
    if args.require_all and result['pending']:
        raise SystemExit('External workflow records are incomplete')

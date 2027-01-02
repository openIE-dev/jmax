"""Compare actual budget-limited replies with the four retained reference exports."""
import hashlib,json,subprocess,sys,tempfile
from pathlib import Path

here=Path(__file__).resolve().parent
base=here.parents[2]/'conformance/evidence'
prior=base/'session-rc15/studies'
latest=base/'stream-rc23'
sys.path.insert(0,str(here.parent/'survival-v1'))
from verify import read_table,error,cases

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def collect(exe,budgets):
    assert sha(exe)=='1cf3b9bedf5dc80d83857a050609bf6d4283eb18fe0b71298928672e607ef318'
    answers={}
    with tempfile.TemporaryDirectory() as home:
        for name,case in sorted(cases.items()):
            packet=(json.dumps(dict(op='replace',source=case['input']),separators=(',',':'))+'\n').encode()
            args=[v for k,n in budgets[name]['limits'].items() for v in ('--'+k,str(n))]
            p=subprocess.run([exe,'--isolate','--address-bytes','67108864',*args,'--stream','--','session','--json'],
                             input=packet,capture_output=True,timeout=30,check=True,cwd=home,
                             env=dict(HOME=home,LANG='C',PATH=''))
            assert not p.stderr and hashlib.sha256(p.stdout).hexdigest()==budgets[name]['reply'],name
            reply=json.loads(p.stdout)
            assert reply['ok'] and not reply['result']['truncated']
            answers[name]=reply['result']['numeric']
    return answers


def report(answers):
    assert answers.keys()==cases.keys() and len(answers)==124
    engines={}
    for engine in ('Julia','R','Octave','MATLAB'):
        path=prior/(engine.lower()+'.txt')
        lines=path.read_text().splitlines()
        values=read_table(lines)
        assert values.keys()==cases.keys()
        rows={}
        for key,case in sorted(cases.items()):
            tol=case.get('atol',1e-12)
            measured=error(answers[key],values[key])
            assert max(measured,error(answers[key],case['expected']),error(values[key],case['expected']))<=tol,(key,engine)
            rows[key]=dict(error=measured,atol=tol)
        engines[engine]=dict(version=lines[0],source=sha(path),results=rows)
    return dict(answers=answers,retained=engines)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable validation')
    if len(sys.argv)==2:
        budgets=json.loads((latest/'linux/json-limits.json').read_text())
        print(json.dumps(report(collect(Path(sys.argv[1]).resolve(),budgets)),indent=2,allow_nan=False))
    else:
        saved=json.loads((latest/'linux/parity.json').read_text())
        assert saved==report(saved['answers'])
        print('PASS 124 exact-budget answers and 496 comparisons with retained exports')

"""Replay the power notebook and challenge each trust boundary on an approved build host."""
from fractions import Fraction as F
import hashlib
import itertools
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

if not __debug__:
    raise RuntimeError("Run with assertions enabled")
runner, engine, lean = map(lambda s: str(Path(s).resolve()), sys.argv[1:4])
book = Path(__file__).resolve().with_name('power.jmnb')
original = book.read_text()
summary = dict(rejections=[], changes={}, tampering=[])


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(action, source, bundle, code=0, prover=lean):
    p = subprocess.run([runner, action, engine, prover, source, bundle], capture_output=True, timeout=110)
    assert p.returncode == code, (p.returncode, p.stderr[:400], p.stdout[:180])
    value = json.loads(p.stderr if code == 1 else p.stdout)
    assert value['status'] == {0:'verified', 1:'unverified', 2:'stale'}[code]
    return value


def edit(text, *changes):
    for before, after in changes:
        assert before in text, before
        text = text.replace(before, after, 1)
    edited.write_text(text)
    return edited


with TemporaryDirectory() as root:
    tmp = Path(root)
    edited = tmp/'edited.jmnb'
    out = tmp/'proof'
    report = run('issue', book, out)
    assert report == run('verify', book, out)
    record = read(out/'certificate.json')
    assert report['theorems'] == 22 and len(report['cells']) == 13
    assert record['cells'] == report['cells']
    assert report['book'] == sha(book) == sha(out/'study.jmnb')
    assert record['engine']['binary'] == sha(Path(engine))
    assert record['prover']['binary'] == sha(Path(lean))
    assert record['engine']['exit'] == record['prover']['exit'] == 0
    assert sha(out/'Bounds.lean') == record['lean_sha256']
    assert sha(out/'axioms.txt') == record['axioms_sha256']
    replay = subprocess.run([lean, 'Bounds.lean'], cwd=out, capture_output=True, timeout=45, check=True)
    assert replay.stdout == (out/'axioms.txt').read_bytes()
    assert b'sorryAx' not in replay.stdout and b'warning:' not in replay.stdout
    # A deliberately false proposition must be rejected by the actual prover.
    bad = tmp/'FalseExample.lean'
    bad.write_text((out/'Bounds.lean').read_text() +
                   '\ntheorem impossible : (0 : Rat) ≤ 36 - (52/10 * (22/100) + 1/10) * (61/2) := by decide +kernel\n')
    result = subprocess.run([lean, bad.name], cwd=tmp, capture_output=True, timeout=45)
    assert result.returncode != 0 and b'error' in result.stdout and b'false' in result.stdout.lower(), result.stdout[-550:]
    summary['false_claim_rejected'] = True
    cells = {f['name']: f for f in record['cells']}
    assert [a['cell'] for a in cells['energy']['assumptions']] == [2,3,5,7]
    assert [a['cell'] for a in cells['fraction']['assumptions']] == [2,3,5,7,9]
    assert [a['cell'] for a in cells['margin']['assumptions']] == [13,14]
    assert cells['energy']['dimension_and_scale'] == [2,1,-2,0,0,0]
    assert cells['fraction']['dimension_and_scale'] == [0]*6
    assert cells['reserve']['observed'] == 5.25
    # Independently enumerate the 64 corners. The threshold is fixed.
    bounds = [(F(a), F(b)) for a,b in [('4.8','5.2'),('.18','.22'),('.05','.1'),
                                        ('29.5','30.5'),('36','39'),('302','306')]]
    corners = []
    for v,a,w,t,j,k in itertools.product(*bounds):
        power = v*a
        draw = power+w
        energy = draw*t
        reserve = j-energy
        corners.append(dict(supply=v, radio=a, standby=w, duration=t, budget=j, casing=k, limitK=F(313),
                            power=power, draw=draw, energy=energy, reserve=reserve,
                            fraction=reserve/j, margin=313-k))
    for name,f in cells.items():
        data = [r[name] for r in corners]
        lo, hi = map(F,f['interval'])
        assert lo <= min(data) <= max(data) <= hi
        if name != 'fraction':
            assert (lo, hi) == (min(data), max(data))
        assert math.isclose(f['observed'], float(F(f['nominal'])), abs_tol=1e-13)
    summary['corners'] = len(corners)
    witness = edit(original, ('supply = 5.0','supply = 5.2'),('radio = 0.2','radio = 0.22'),
                   ('standby = 0.075','standby = 0.1'),('duration = 30.0','duration = 30.5'),('budget = 37.5','budget = 36.0'))
    worst = run('issue',witness,tmp/'corner')
    reserve = next(f for f in worst['cells'] if f['name']=='reserve')
    assert F(reserve['nominal']) == F(-971,500)
    assert math.isclose(reserve['observed'],-1.942,abs_tol=1e-12)
    summary['worst_reserve'] = reserve['nominal']
    downstream = ['supply','power','draw','energy','reserve','fraction']
    for name, before, after, impacted in [
        ('assumption','tolerance S1','tolerance S4',downstream),
        ('nominal','supply = 5.0','supply = 4.9',downstream),
        ('interval','4.8 5.2','4.9 5.1',downstream),
        ('claim','0.86 1.15','0.80 1.30',downstream[1:]),
        ('expression','supply * radio','radio * supply',downstream[1:]),
        ('alternative','budget - energy','budget - reserve_bad',None),
        ('thermal','S2','S3',['casing','margin']),
        ('prose','Standby and radio','Radio and standby',[]),
    ]:
        source = edit(original,(before,after))
        if impacted is None:
            run('verify',source,out,1)
            continue
        status = run('verify',source,out,2)
        assert status['invalidated'] == impacted and not status['removed']
        assert set(status['same_dependencies']) == set(cells)-set(impacted)
        summary['changes'][name] = impacted
    for name, before, after, message in [
        ('negative reserve','#@derive J','#@bound J 0.0 13.0','Claim excludes'),
        ('denominator','36.0 39.0','-1.0 39.0','includes zero'),
        ('prefix','input A','input mA','dimension and scale'),
        ('unit','input A','input K','dimension and scale'),
        ('incompatible sum','power + standby','power + supply','Incompatible units'),
        ('unknown unit','input V','input kgf','Unknown unit'),
        ('outside','supply = 5.0','supply = 5.3','outside'),
        ('forward','supply * radio','budget * radio','forward reference'),
        ('unsupported','supply * radio','supply ^ radio','Choose'),
        ('omitted annotation','#@input V','#input V','Expected'),
        ('extra source','supply * radio','supply * radio + standby','Expected'),
    ]:
        target = tmp/'invalid'
        rejected = run('issue',edit(original,(before,after)),target,1)
        assert message in rejected['reason'] and not target.exists(), rejected
        summary['rejections'].append(name)
    for name in ('study.jmnb','certificate.json','Bounds.lean','axioms.txt'):
        f = out/name
        saved = f.read_bytes()
        f.write_bytes(saved + b' ')
        run('verify',book,out,2 if name=='study.jmnb' else 1)
        f.write_bytes(saved)
        summary['tampering'].append(name)
    run('issue',book,out,1)
    run('issue',book,tmp/'absent',1,str(tmp/'no-lean'))
    assert not (tmp/'absent').exists()
    # Signed multiplication, negative divisor and metric prefix checks.
    negative = [
        '#@input V -3.0 4.0 bipolar\nlet signal = -1.0\nsignal',
        '#@input mA -2.0 -1.0 sink\nlet sink = -1.5\nsink',
        '#@bound mW -8.0 6.0\nlet load = signal * sink\nload',
        '#@bound V -6.0 8.0\nlet ratio = load / sink\nratio',
    ]
    edited.write_text(json.dumps(dict(schema='jmax.notebook.v1',cells=[dict(type='code',source=c) for c in negative])))
    signed = run('issue',edited,tmp/'negative')
    assert signed['cells'][2]['interval'] == ['-8','6']
    assert signed['cells'][3]['interval'] == ['-6','8']
    assert signed['cells'][3]['observed'] == -1.0
    summary['signed_division'] = True
    summary['receipt'] = sha(out/'certificate.json')
    summary['proof'] = sha(out/'Bounds.lean')
    summary['theorems'] = report['theorems']
    summary['missing_prover_rejected'] = True
    print(json.dumps(summary,sort_keys=True))

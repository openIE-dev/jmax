"""Run after the C and Rust clients, from the SDK directory."""
import copy
import gc
import json
import math
import platform
import struct
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'python'))
import jmax as jm

if not __debug__:
    raise RuntimeError("Run with Python assertions enabled")

def read(path):
    return json.loads(Path(path + '.json').read_text(encoding='utf-8'))

def compare(actual, expected):
    if isinstance(expected, dict):
        assert actual.keys() == expected.keys()
        for key in expected:
            compare(actual[key], expected[key])
    elif isinstance(expected, list):
        assert len(actual) == len(expected)
        for a, b in zip(actual, expected):
            compare(a, b)
    elif isinstance(expected, float):
        assert math.isclose(actual, expected, abs_tol=1e-10, rel_tol=1e-10), (actual, expected)
    else:
        assert actual == expected, (actual, expected)

def expect(fn, code, error=jm.JMaxError):
    try:
        fn()
    except error as exc:
        assert exc.code == code and str(exc)
        return str(exc)
    raise AssertionError("Expected error %d" % code)

def worker(arg):
    with arg, arg.clone() as other:
        return (arg + other).mean().values()

def run():
    product = struct.unpack('<4d', Path('c.bin').read_bytes())
    sums = struct.unpack('<2d', Path('rust.bin').read_bytes())
    assert product == (22, 28, 49, 64) and sums == (73, 96)
    original = read('data/solar')
    assert read('c') == original
    with jm.Table(original) as table, table.column('power_W') as power:
        assert math.isnan(power.values()[4])
        expect(lambda: table.column(0), 3)
        with jm.Array((), [2]) as scale:
            expanded = table.append('double_W', power * scale)
    expect(lambda: power.values(), 2, jm.ClosedError)
    with expanded, jm.Table(read('rust-expanded')) as rust:
        assert expanded.columns() == rust.columns()
        with rust.group('站点', 'double_W') as grouped:
            data = grouped.columns()
            assert data == read('rust')
            assert data[0]['values'] == ['北','Sud',''] and data[1]['values'] == [192,60,6]
            Path('python.json').write_text(json.dumps(data), encoding='utf-8')
    with jm.Array([2], sums) as vector:
        saved = expect(lambda: vector.reshape([3]), 4, jm.ShapeError)
        copies = [copy.copy(vector) for _ in range(128)]
    vector.close()
    with ThreadPoolExecutor(4) as pool:
        assert list(pool.map(worker, copies)) == [[169]] * len(copies)
    assert saved
    with jm.Array([0, 3], []) as empty, jm.Array([1, 3], [2,3,4]) as row:
        assert (empty + row).shape == (0, 3) and (empty * row).values() == []
    expect(lambda: jm.Array([1]*17, [0]), 6)
    expect(lambda: jm.learn({}), 7, jm.ModelError)
    predictions = {}
    for name, source in [('ridge','c-fit'), ('logistic','rust-fit'), ('kmeans',None)]:
        job = read('data/' + name)
        fit = jm.learn(job)
        compare(fit, read('data/' + name + '-report'))
        if source:
            compare(fit, read(source))
        model = fit['model']
        compare(jm.learn(dict(op='inspect', model=model)), model)
        request = dict(op='predict', model=model, **read('data/batch'))
        result = jm.learn(request)
        compare(result, read('data/' + name + '-prediction'))
        predictions[name] = result['predictions']
        request['features'] = ['bad'] * 3
        expect(lambda: jm.learn(request), 7, jm.ModelError)
    return dict(machine=platform.machine(), product=product, sums=sums,
                table=data, predictions=predictions)

assert jm.live_handles() == 0
receipt = run()
garbage = [jm.Array([], [1])]
garbage.append(garbage)
del garbage
gc.collect()
assert jm.live_handles() == 0
print('BRIDGE_DATA', json.dumps(receipt, allow_nan=False))
print('PASS Python 128 threaded copies, nullable UTF-8, 3 models, errors, GC, 0 live handles')

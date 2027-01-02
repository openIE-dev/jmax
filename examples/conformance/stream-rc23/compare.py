"""Rebuild per-platform agreement with the retained reference exports."""
import hashlib
import json
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
evidence = here.parents[2] / 'conformance/evidence'
base = evidence / 'stream-rc23'
sys.path.insert(0, str(here.parent / 'survival-v1'))
from verify import read_table, error, cases


def compare(record):
    answers = record['answers']
    if set(answers) != set(cases) or len(cases) != 124:
        raise ValueError('Incomplete case inventory')
    results = {}
    for engine in ('Julia', 'R', 'Octave', 'MATLAB'):
        path = evidence / 'session-rc15/studies' / (engine.lower()+'.txt')
        values = read_table(path.read_text().splitlines())
        if values.keys() != cases.keys():
            raise ValueError(engine)
        failures = {}
        for key, case in sorted(cases.items()):
            frame = (json.dumps(dict(op='replace',source=case['input']),separators=(',',':'))+'\n').encode()
            reply = answers[key]
            if hashlib.sha256(frame).hexdigest() != reply['input']:
                raise ValueError(key)
            tol = case.get('atol',1e-12)
            if error(values[key],case['expected']) > tol:
                raise ValueError((key,engine))
            if not reply['ok'] or reply['value'] is None:
                failures[key] = 'no numeric answer'
            elif max(error(reply['value'],values[key]),error(reply['value'],case['expected'])) > tol:
                failures[key] = 'outside tolerance'
        results[engine] = dict(passed=124-len(failures), failures=failures,
                               reference=hashlib.sha256(path.read_bytes()).hexdigest())
    return results


if __name__ == '__main__':
    reports = ['arm64/native-report.json','linux/native-report.json','linux2/native-report.json','status24/native-report.json']
    data = {name: compare(json.loads((base/name).read_bytes())) for name in reports}
    if sys.argv[1:] == ['--report']:
        print(json.dumps(data,indent=2,allow_nan=False))
    else:
        if data != json.loads((base/'comparisons.json').read_text()):
            raise ValueError('Changed comparison')
        for key, engines in data.items():
            count = sum(engine['passed'] for engine in engines.values())
            print(key,count,'/ 496 comparisons')
            if count != 496:
                raise ValueError(key)

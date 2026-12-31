"""Compare cold isolated sessions with reuse on identical independent edits."""
import hashlib, json, math, os, sys, time
from pathlib import Path
from statistics import median
from resident import Session
sys.path.insert(0, str(Path(sys.argv[2]).resolve()))
from workloads import source, expected, SPEC

exe = Path(sys.argv[1]).resolve()
os.sched_setaffinity(0, {int(sys.argv[3])})
out = dict(cpu=int(sys.argv[3]), sha256=hashlib.sha256(exe.read_bytes()).hexdigest(), tasks={})
if not __debug__ or out['sha256'] != '2fd74b344a97551d390bc8cb91be4426a6fe3a2199fad337260f0726521f6faf':
    raise ValueError('Expected signed Linux rc.13 and assertions')
with Session(exe) as p:
    assert p.replace('let sample = 77\nsample')['ok']
    assert not p.replace('sample')['ok']
    assert p.replace('6*7')['result']['numeric'] == 42
    for invalid in ('a'*65537, 'ä'*32768):
        try:
            p.replace(invalid)
        except ValueError:
            continue
        raise ValueError('input limit')
    assert p.remaining == 61
with Session(exe) as p:
    try:
        p.replace('clientSecret=PRIVATE_SAMPLE')
    except RuntimeError:
        assert p.remaining == 0
    else:
        raise ValueError('expected rejection')
for task in SPEC['workloads']:
    pairs = out['tasks'][task] = []
    with Session(exe) as worker:
        for i in range(55):
            expr = json.loads(source('candidate', task, i))['source']
            pair = {}
            for key in (('cold','session') if i%2 == 0 else ('session','cold')):
                start = time.perf_counter_ns()
                if key == 'cold':
                    with Session(exe) as fresh:
                        answer = fresh.replace(expr)
                        elapsed = time.perf_counter_ns()-start
                else:
                    answer = worker.replace(expr)
                    elapsed = time.perf_counter_ns()-start
                assert answer['ok'] and not answer['result']['truncated']
                assert math.isclose(answer['result']['numeric'], expected(task,i), **SPEC['tolerance'])
                pair[key] = elapsed
            pairs.append(pair)
    print(task, [median(row[k] for row in pairs) for k in ('cold','session')], flush=True)
Path('resident.json').write_text(json.dumps(out)+'\n')

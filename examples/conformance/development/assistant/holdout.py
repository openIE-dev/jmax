"""JMax assistant benchmark v1. Reference answers stay outside the planner."""
from pathlib import Path
import hashlib
import json
import math
import random
import statistics as stats
import subprocess
import sys
import tempfile

VERSION = "study-holdout-v1"
RUST = "53815f96390e7e88734fcf29bad6bce8ca4de086"
# Freeze the study compiler before drawing new synthetic measurements.
SEED = int(RUST[:16], 16)


def tasks():
    rng = random.Random(SEED)
    rows = []
    for k in range(4):
        n = [7, 12, 29, 41][k]

        def draw(lo, hi):
            return [rng.randint(lo, hi) for _ in range(n)]

        def add(group, question, columns, answer, units):
            identifier = f"{group}-{n}"
            rows.append(dict(
                id=identifier,
                request=dict(question=question, dataset=f"{identifier}.csv",
                             columns=[dict(name=a, unit=b, values=c) for a, b, c in columns]),
                reference=answer, units=units))

        watts, dt = draw(-1500, 4500), draw(5, 300)
        trace = [('panel', 'mW', watts), ('span', 'ms', dt)]
        add('variable', 'Please integrate panel power over each span in J', trace,
            [sum(a*b for a,b in zip(watts,dt))/1e6], ['J'])
        add('periodic', 'Estimate the net energy from panel every 7 s in mWh', trace[:1],
            [sum(watts)*7/3600], ['mWh'])
        add('conversational', 'How much energy did the panel generate over these intervals?', trace,
            [sum(a*b for a,b in zip(watts,dt))/1e6], ['J'])
        db = draw(-117, -65)
        add('threshold', 'Give receiver headroom against -97.5 dBm for beacon', [('beacon','dBm',db)],
            [min(db)+97.5, stats.mean(db)+97.5, max(db)+97.5], ['dB']*3)
        sent = draw(8, 200)
        ok = [rng.randint(1,x) for x in sent]
        energies = draw(30, 300)
        counts = [('sent','count',sent),('received','count',ok),('draw','mJ',energies)]
        add('pooled', 'Compute packet delivery percentage and energy cost per message', counts,
            [100*sum(ok)/sum(sent),sum(energies)/(1000*sum(ok))], ['%','J/delivery'])
        hz = draw(10, 5000)
        add('frequency', 'Report the minimum and maximum of tone in MHz', [('tone','kHz',hz)],
            [min(hz)/1000,max(hz)/1000], ['MHz','MHz'])
        current = draw(-6500, 2500)
        add('signed', 'What are the median and spread of bias in A?', [('bias','mA',current)],
            [stats.median(current)/1000,(max(current)-min(current))/1000], ['A','A'])
        lengths = draw(50, 100000)
        add('distance', 'Summarize the readings of 深度 in km', [('深度','m',lengths)],
            [stats.mean(lengths)/1000,min(lengths)/1000,max(lengths)/1000], ['km']*3)
        add('rms', 'Calculate root mean square current in A', [('current','mA',current)],
            [math.sqrt(sum(x*x for x in current)/n)/1000], ['A'])
        add('dispersion', 'Find the sample standard deviation of tone in kHz', [('tone','kHz',hz)],
            [stats.stdev(hz)], ['kHz'])
        add('regression', 'Estimate the linear slope of bias against span in A/s',
            [('span','ms',dt),('bias','mA',current)], [stats.linear_regression(dt,current).slope], ['A/s'])
        add('loss', 'What fraction of sent packets failed?', counts,
            [1-sum(ok)/sum(sent)], ['1'])
        add('bad_units', 'Give me the mean of tone in V', [('tone','kHz',hz)], None, [])
        add('bad_source', 'Summarize bias cite unprovided.csv', [('bias','mA',current)], None, [])
    return rows


def close(a,b):
    return isinstance(a,list) and len(a)==len(b) and all(
        math.isclose(x,y,rel_tol=1e-10,abs_tol=1e-12) for x,y in zip(a,b))


def score(cli):
    cases=tasks()
    replies=json.loads(subprocess.check_output(
        ['node','holdout.mjs'],input=json.dumps([t['request'] for t in cases]).encode()))
    results=[]
    for task, reply in zip(cases,replies,strict=True):
        item=dict(id=task['id'],expected=task['reference'],units=task['units'])
        answer=task['reference']
        if 'declined' in reply:
            item.update(outcome='correct refusal' if answer is None else 'declined',
                        reason=reply['declined'])
        else:
            plan=reply['plan']
            with tempfile.TemporaryDirectory() as td:
                path=Path(td)/'held.jmnb'
                path.write_text(json.dumps(plan['notebook']))
                lines=subprocess.check_output([cli,'notebook',str(path),'--fresh','--json'],text=True)
                cells=[json.loads(x) for x in lines.splitlines() if x]
            values=[x['result']['numeric'] for x in cells if x['cell']>1 and x['ok']]
            units=[c['unit'] for c in plan['claims']]
            ok=(answer is not None and units==task['units'] and
                close(reply['values'],answer) and close(values,answer))
            item.update(outcome='correct' if ok else 'incorrect', script=reply['values'],
                        notebook=values,actual_units=units,
                        source_sha256=hashlib.sha256(plan['source'].encode()).hexdigest())
        results.append(item)
    return dict(version=VERSION, rust=RUST,seed=str(SEED),
                corpus_sha256=hashlib.sha256(json.dumps(cases,sort_keys=True).encode()).hexdigest(),
                results=results)


if __name__=='__main__':
    print(json.dumps(score(sys.argv[1]),indent=2,ensure_ascii=False))

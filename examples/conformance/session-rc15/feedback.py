"""Analytic references for the two unedited JMax hybrid examples. Standard library only."""
import argparse
import csv
from fractions import Fraction as F
import io
import math
from pathlib import Path


def regulator():
    # P_load = 3 - P_load/2. During charge, dE/dt = 5 - 2.
    # The off interval lasts 1 s and each recharge lasts 2/3 s.
    switches = [(F(0), 'b4', 'on', 0, 5, F(1, 2), 1)]
    for i in range(5):
        off = F(5, 6) + i*F(5, 3)
        switches.append((off, 'b4', 'off', 5, 0, 3, 1))
        if off+1 <= 8:
            switches.append((off+1, 'b4', 'on', 0, 5, 1, 1))
    samples = []
    for i in range(161):
        t = F(i, 20)
        last = max(event for event in switches if event[0] <= t)
        energy = last[5] + (last[4]-2)*(t-last[0])
        samples.append((t, energy, 1))
    return samples, switches


def sampled():
    # Exact affine evolution between ticks. All times below are rational seconds.
    changes = {F(37, 100): 'b1'}
    changes.update({F(4+30*i, 100): 'b2' for i in range(8)})
    changes.update({F(i, 5): 'b5' for i in range(13)})
    grid = {F(i, 20) for i in range(49)}
    outputs = {'b1': 0, 'b2': 0, 'b5': 0}
    x, last = F(2), F(0)
    samples, events = [], []
    for t in sorted(grid | set(changes)):
        x += (t-last)*outputs['b5']
        last = t
        if t in changes:
            node = changes[t]
            old = outputs[node]
            outputs[node] = {'b1': 3, 'b2': outputs['b1'], 'b5': F(4, 5)*(outputs['b2']-x)}[node]
            events.append((t, node, 'step' if node=='b1' else 'sample',
                           old, outputs[node], x, outputs['b5']))
        if t in grid:
            samples.append((t, x, outputs['b5']))
    return samples, events


def compare(text, header, expected, label, tolerance=1e-10):
    rows = list(csv.reader(io.StringIO(text)))
    if not rows or rows[0] != header.split(',') or len(rows)-1 != len(expected):
        raise ValueError(f'{label} shape or header mismatch')
    worst = 0.
    for n, (actual, ref) in enumerate(zip(rows[1:], expected)):
        if len(actual) != len(ref):
            raise ValueError(f'{label} row {n} width')
        for column, (a, r) in enumerate(zip(actual, ref)):
            if isinstance(r, str):
                if a != r:
                    raise ValueError(f'{label} row {n} transition mismatch')
                continue
            error = abs(float(a)-float(r))
            if not math.isfinite(error) or error > tolerance:
                raise ValueError(f'{label} row {n} column {column} error {error}')
            worst = max(worst, error)
    return worst


def validate(name, traces, transitions, coarse=None):
    samples, events = {'hybrid': regulator, 'sampled': sampled}[name]()
    header = 'time_s,block,event,before,after,b7,b8'
    peak = max(compare(traces, 'time_s,b7,b8', samples, name+' samples'),
               compare(transitions, header, events, name+' events'))
    if coarse is not None:
        peak = max(peak, compare(coarse, header, events, name+' coarse events'))
    return f'PASS {name} {len(samples)} samples {len(events)} events max error {peak:.6g}'


def compare_grid(path, traces, transitions):
    """Validate every 10 ms row, including points between logged scope samples."""
    validate("sampled", traces, transitions)
    scope = list(csv.reader(io.StringIO(traces)))[1:]
    events = list(csv.reader(io.StringIO(transitions)))[1:]
    source = list(csv.reader(io.StringIO(path.read_text(encoding="utf-8-sig"))))
    if not source or source[0] != ["time_s", "voltage_V", "action_V_per_s"] or len(source) != 242:
        raise ValueError("Expected a 241-point 10 ms grid")
    worst = 0.0
    for k, row in enumerate(source[1:]):
        if len(row) != 3 or not all(math.isfinite(float(v)) for v in row) or abs(float(row[0])-k/100) > 1e-10:
            raise ValueError(f"Missing or invalid time point {k}")
        # On this plant all 200 ms action ticks coincide with a 50 ms scope sample.
        # The output between them is affine, including the 370 ms command step.
        time, voltage, slope = map(float, scope[k//5])
        diff = max(abs(float(row[1]) - (voltage+(k/100-time)*slope)), abs(float(row[2])-slope))
        if diff > 1e-8:
            raise ValueError(f"Mismatch at {k*10} ms, maximum absolute difference {diff:.6g}")
        worst = max(worst, diff)
    for event in events:
        row = source[1+round(float(event[0])*100)]
        worst = max(worst, *(abs(float(a)-float(b)) for a,b in zip(event[-2:],row[-2:])))
    if worst > 1e-8:
        raise ValueError(f"Transition mismatch {worst}")
    return dict(times=241, samples=len(scope), events=len(events), max_abs_error=worst)


def compare_simulink(path, traces, transitions):
    result = compare_grid(path, traces, transitions)
    print(f"Compared all 241 times and 22 events. Maximum difference {result['max_abs_error']:.6g}")


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('case', choices=['hybrid','sampled'])
    ap.add_argument('scopes', type=Path)
    ap.add_argument('events', type=Path)
    refs = ap.add_mutually_exclusive_group()
    refs.add_argument('--simulink', type=Path)
    refs.add_argument('--grid', type=Path, help="independent 10 ms reference CSV")
    args = ap.parse_args()
    values = args.scopes.read_text()
    events = args.events.read_text()
    print(validate(args.case, values, events))
    if args.grid:
        if args.case != "sampled":
            ap.error("--grid needs the sampled model")
        print(compare_grid(args.grid,values,events))
    if args.simulink:
        if args.case != 'sampled':
            ap.error('--simulink needs the sampled model')
        compare_simulink(args.simulink, values, events)

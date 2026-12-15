"""Closed-form reference for the two released JMax voltage controller studies."""
import csv
from fractions import Fraction as F
import io
import math
from pathlib import Path

CASES = ('sampled', 'coincident')
FILES = ('scopes.csv', 'events.csv', 'sil.csv', 'target.csv')


def reference(case):
    # Exact solution of x[n+1] = q*x[n] + (1-q)*r[n], q = 1 - K/5.
    # At the 0.6 s simultaneous tick the controller still reads the old hold.
    if case == 'sampled':
        k, x0, r0, command, step, offset = F(4,5), 2, 0, 3, 370, 40
    elif case == 'coincident':
        k, x0, r0, command, step, offset = F(5,4), -1, F(1,2), 4, 600, 0
    else:
        raise ValueError('Unknown scenario')
    q = 1-k/5
    x1 = q*x0+(1-q)*r0
    x4 = x1*q**3
    sample_ticks = set(range(offset,2401,300))
    control_ticks = set(range(0,2401,200))
    reports = set(range(0,2401,50))
    acquired = min(t for t in sample_ticks if t>=step)

    def state(t):
        n = t//200
        xn = x0 if n==0 else x1*q**(n-1) if n<4 else command+(x4-command)*q**(n-4)
        target = r0 if n==0 else 0 if n<4 else command
        u = k*(target-xn)
        return xn + u*F(t%200,1000), u

    samples, events, trace = [], [], []
    old_command, old_ref, old_action = 0,r0,0
    for t in sorted(reports|sample_ticks|control_ticks|{step}):
        x, u = state(t)
        stamp = F(t,1000)
        cmd = command if t>=step else 0
        held = command if t>=acquired else 0
        trace.append((t*1000000,cmd,held,x,u,int(t in sample_ticks),int(t in control_ticks)))
        if t in reports:
            samples.append((stamp,x,u))
        if t==step:
            events.append((stamp,'b1','step',old_command,cmd,x,u))
        if t in sample_ticks:
            events.append((stamp,'b2','sample',old_ref,held,x,u))
        if t in control_ticks:
            events.append((stamp,'b5','sample',old_action,u,x,u))
        old_command,old_ref,old_action = cmd,held,u
    return samples,events,trace


def compare(data,header,reference,exact):
    rows = list(csv.reader(io.StringIO(data)))
    if len(rows)!=len(reference)+1 or rows[0]!=header.split(','):
        raise ValueError('Wrong controller trace shape or columns')
    peak = 0.
    for i,(row,expected) in enumerate(zip(rows[1:],reference)):
        if len(row)!=len(expected):
            raise ValueError('Wrong trace row width')
        for j,(a,b) in enumerate(zip(row,expected)):
            if j in exact:
                if a!=str(b):
                    raise ValueError(f'Schedule or transition mismatch at {i}, {j}')
            else:
                error = abs(float(a)-float(b))
                budget = 1e-12 if j==0 else 1e-11
                if not math.isfinite(error) or error>budget:
                    raise ValueError(f'Controller budget exceeded at {i}, {j}')
                peak = max(peak,error)
    return peak


def validate(case,files):
    samples,events,trace = reference(case)
    scope_error = compare(files['scopes.csv'],'time_s,voltage_V,action_V_per_s',samples,())
    event_error = compare(files['events.csv'],'time_s,block,event,before,after,voltage_V,action_V_per_s',events,(1,2))
    errors = [compare(files[n],'ns,command_v,reference_v,voltage_v,action_v_per_s,sampled,updated',trace,(0,5,6))
              for n in ('sil.csv','target.csv')]
    if files['sil.csv']!=files['target.csv']:
        raise ValueError('Software and target CSV bytes differ')
    return (f'PASS {case} {len(samples)} samples {len(events)} events {len(trace)} ticks per machine, '
            f'max model error {max(scope_error,event_error):.6g}, max controller error {max(errors):.6g}')


if __name__=='__main__':
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--run',type=Path,help='Local generated/ folder from run.sh')
    config = ap.parse_args()
    for case in CASES:
        d = Path(__file__).parent/'reference'/case
        files = {n:(d/n).read_text() for n in FILES}
        print(validate(case,files))
        if config.run:
            generated = config.run/case
            fresh = {n:(generated/n).read_text() for n in ('scopes.csv','events.csv')}
            fresh['target.csv'] = (generated/'trace.csv').read_text()
            print('Local',validate(case,{**files,**fresh}))

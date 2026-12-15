"""Independent solar energy reference and version check. Python standard library."""
import csv
from fractions import Fraction as F
import io
import json
import math
from pathlib import Path


def check(ok, what):
    if not ok:
        raise ValueError(what)


def verify_station(doc):
    check(doc['schema'] == 'jmax.project.v1' and len(doc['versions']) == 1, 'Expected versioned project')
    v = doc['versions'][0]
    check(v['name'] == 'Commissioning', 'Missing commissioning checkpoint')
    systems = [dict(id='s1', parent='root', name='Station'), dict(id='s2', parent='s1', name='Harvester')]
    overcast = dict(name='Overcast', values={'b1.value':48, 'b1.at':15, 'b2.value':0.82, 'b3.value':360})
    for state, pilot in [(doc['current'], False), (v['state'], True)]:
        check(state['systems'] == (systems[:1] if pilot else systems), 'Wrong subsystem hierarchy')
        panel = 's1' if pilot else 's2'
        check(state['owners'] == dict(b1=panel,b2=panel,b3='s1'), 'Wrong subsystem membership')
        check(state['sets'] == ([] if pilot else [overcast]) and state['active'] == ('' if pilot else 'Overcast'),
              'Wrong parameters or active set')
        g = state['graph']
        check(g['schema']=='jmax.diagram.v1' and g['name']=='Solar station' and g['steps']==240 and g['duration']==60,
              'Wrong model timing')
        blocks = [
            ('step','Panel','W',120,28,48,dict(at=10)),
            ('gain','Pilot converter' if pilot else 'Converter','W',0.75 if pilot else 0.82,232,48,dict(factor='1')),
            ('integrator','Stored energy','J',360,436,48,{}),
            ('scope','Battery','Wh',0,640,48,{}),
            ('scope','Power','W',0,436,184,{}),
        ]
        check(g['blocks'] == [dict(id=f'b{i}',kind=k,label=l,unit=u,value=v,x=x,y=y,**extra)
                              for i,(k,l,u,v,x,y,extra) in enumerate(blocks,1)], 'Wrong block layout or settings')
        check(g['wires'] == [{'from':f'b{a}', 'to':f'b{b}', 'port':'a'} for a,b in [(1,2),(2,3),(3,4),(2,5)]],
              'Wrong boundary wiring')


def verify_outputs(data):
    check(data['events'].splitlines() == ['time_s,block,event,before,after,b4,b5', '15,b1,step,0,48,0.1,39.36'],
          'Wrong step transition')
    peak = 0.0
    for case, watts, percent, start in [('pilot',120,75,10),('base',120,82,10),('csv',48,82,15),('edited',72,82,15)]:
        rows = list(csv.reader(io.StringIO(data[case])))
        check(len(rows)==242 and rows[0]==['time_s','b4','b5'], 'Wrong scopes or sample count')
        for i,row in enumerate(rows[1:]):
            t = F(i,4)
            p = F(watts*percent,100) if t>=start else 0
            energy = (360+p*max(0,t-start))/3600
            check(len(row)==3, 'Wrong scope row')
            for value, expected in zip(row, (t,energy,p)):
                delta = abs(float(value)-float(expected))
                check(math.isfinite(delta) and delta<=1e-11, f'Wrong {case} sample {i}')
                peak = max(peak,delta)
    return peak


if __name__ == '__main__':
    directory = Path(__file__).resolve().parent
    verify_station(json.loads((directory/'station.jmdp').read_text(encoding='utf8')))
    data = {key:(directory/(key+'.csv')).read_text() for key in ('overcast','base','pilot','edited','events')}
    data['csv'] = data.pop('overcast')
    print(f'PASS analytic project 964 sample times and 1928 scope values. Maximum error {verify_outputs(data):.6g}')

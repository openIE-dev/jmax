"""Export the union of actual numeric coefficients used by all six panels."""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path('performance').resolve()))
from workloads import SPEC,source
from vectors import vector

def rows():
    for index,(task,n) in enumerate(SPEC['workloads'].items(),1):
        ids={edit for name in ('original','confirm','fresh') for r in range(33)
             for w in range(9) for edit in vector(name,task,r,w)}
        for edit in sorted(ids):
            if task=='harvest':
                a,b=f'{(9000+edit)/1000:.3f}',f'{math.pi/n:.17f}'
            elif task=='projection':
                a,b=f'{2*math.pi*(23+edit)/n:.17f}','0.25'
            elif task=='delivery':
                a,b=f'{(8000+edit)/1e8:.8f}','3'
            elif task=='variance':
                a,b=f'{(1000+edit)/1000:.3f}',f'{(n+1)*(1000+edit)/2000:.4f}'
            else:
                raise ValueError(task)
            expression=source('candidate',task,edit).decode()
            assert a in expression and b in expression
            yield f'{index}\t{edit}\t{n}\t{a}\t{b}\n'

if __name__=='__main__':
    with open('inputs.tsv','w') as f:
        f.writelines(rows())

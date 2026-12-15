"""Replay from any working directory with Python 3.11+ and JMax 0.1.17."""
import argparse
import hashlib
import json
import math
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOL = 1e-11


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def equal(a, b):
    if isinstance(b, (list, tuple)):
        check(len(a)==len(b), 'different lengths')
        for u,v in zip(a,b):
            equal(u,v)
    else:
        check(math.isfinite(a) and abs(a-b) <= TOL*max(1,abs(b)), f'{a} vs {b}')


def transpose(a):
    return [list(row) for row in zip(*a)]


def product(a,b):
    return [[math.fsum(x*y for x,y in zip(row,col)) for col in transpose(b)] for row in a]


def dense(a):
    m,n,p,j,v = (a[k] for k in ('rows','cols','indptr','indices','values'))
    check(len(p)==m+1 and p[0]==0 and p[-1]==len(j)==len(v)==a['nnz'], 'CSR shape')
    result=[[0.]*n for _ in range(m)]
    for row in range(m):
        check(p[row]<=p[row+1], 'CSR row pointers')
        last=-1
        for k in range(p[row],p[row+1]):
            check(last<j[k]<n,'CSR column order')
            result[row][j[k]]=v[k]
            last=j[k]
    return result


def factor(f,a):
    perm=f['permutation']
    check(sorted(perm)==list(range(len(a))), 'not a permutation')
    l,u=map(dense,(f['lower'],f['upper']))
    for i in range(len(a)):
        equal(l[i][i],1.)
        equal(l[i][i+1:], [0.]*(len(a)-i-1))
        equal(u[i][:i], [0.]*i)
    lu=product(l,u)
    equal([lu[k] for k in perm],a)


def solve(r, x, a, b):
    check(r['converged'] is True and r['reason']=='converged', 'unexpected stop')
    equal(r['x'],x)
    ax=product(a,[[u] for u in r['x']])
    norm=math.dist([v[0] for v in ax],b)
    equal(norm,r['residual'])
    check(norm < 1e-10 and r['residual']<=r['threshold'],'residual above target')


def references():
    rows=(ROOT/'reference.csv').read_text().splitlines()
    check(rows[0]=='Julia 1.11.9','unexpected reference')
    return {k:list(map(float,values)) for k,*values in (s.split(',') for s in rows[1:])}


def validate_browser(snapshot, ref):
    r=lambda k:snapshot[k]['matrix']
    a=dense(r('grid'))
    expected=[[([4,5,4,4,3][i] if i==j else -int(abs(i-j)==1)) for j in range(5)] for i in range(5)]
    equal(a,expected)
    factor(r('factors'),a)
    equal(r('factors')['condition'],ref['condition'][0])
    check(r('factors')['exact'] is True and r('factors')['warning']=='','condition scope')
    for key in ('solved','direct'):
        solve(r(key),ref['grid'],a,[1,0,2,0,1])
    check((r('solved')['method'],r('solved')['preconditioner'])==('cg','jacobi') and
          r('direct')['method']=='ldlt','wrong solve path')
    limited=r('limited')
    check(limited['reason']=='iteration_limit' and limited['iterations']==1 and not limited['converged']
          and limited['residual']>limited['threshold'], 'unconverged result')
    check('Ill-conditioned' in r('diagnostic')['warning'] and r('diagnostic')['condition']==1e12,'missing warning')
    factor(r('lu'),[[0,2],[1,3]])
    check(r('lu')['permutation']==[1,0], 'missing pivot')


def script_cases():
    cases={'grid':(ROOT/'grid.jm').read_text(),'factors':(ROOT/'factors.jm').read_text()}
    for m,n in [(2,5),(5,2),(4,4)]:
        a=[[float((i*7+j*2)%11-5+7*(i==j)) for j in range(n)] for i in range(m)]
        cases[f'qr_{m}_{n}']=f'let a = {a}\nlet q = qr_q(a)\nlet r = qr(a)\nr'
    base='let a = sparse([0,0,1,1,1,2,2],[0,1,0,1,2,0,2],[4,-1,2,6,1,1,5],3,3)\n'
    for method in ('gmres','bicgstab'):
        for pre in ('jacobi','identity','ilu0'):
            cases[method+'_'+pre]=base+f'krylov(a,[1,2,3],"{method}","{pre}",1e-11,0.0,50)'
    cases['zero']=base+'krylov(a,[0,0,0],"gmres","identity",1e-8,0.0,50)'
    cases['sampled']='let i = linspace(0.0,128.0,129)\nlet a = sparse(i,i,linspace(1.0,129.0,129),129,129)\nsplu(a)'
    cases['large']='let i = linspace(0.0,2047.0,2048)\nlet b = linspace(1.0,2048.0,2048)\nlet a = sparse(i,i,b,2048,2048)\nkrylov(a,b,"cg","jacobi",1e-10,0.0,3)'
    return cases


def validate(runs,ref):
    check(set(runs)==set(script_cases()), 'missing case')
    def variables(k):
        return {v['name']:v for v in runs[k]['variables']}
    grid,details=variables('grid'),variables('factors')
    validate_browser({**grid,**details},ref)
    equal(grid['recovered']['numeric'],[1,0,2,0,1])
    equal(grid['volts']['numeric'],ref['grid'])
    solve(details['answer']['matrix'],ref['pivot'],[[0,2],[1,3]],[4,7])
    equal(sum(transpose(details['lower']['numeric']),[]),ref['chol'])
    equal(details['k']['numeric'],ref['kappa'][0])
    for name in runs:
        if name.startswith('qr_'):
            a,q,r=(variables(name)[x]['numeric'] for x in ('a','q','r'))
            check(len(q)==len(r)==len(a) and len(r[0])==len(a[0]),'full QR shape')
            equal(product(q,r),a)
            equal(product(transpose(q),q),[[float(i==j) for i in range(len(q))] for j in range(len(q))])
            equal(sum(product(transpose(r),r),[]),ref[name])
        if name.startswith(('gmres_','bicgstab_')):
            r=runs[name]['result']['matrix']
            check(r['method']+'_'+r['preconditioner']==name,'preconditioner drift')
            solve(r,ref['general'],[[4,-1,0],[2,6,1],[1,0,5]],[1,2,3])
    check(runs['zero']['result']['matrix']['iterations']==0,'zero rhs')
    bound=runs['sampled']['result']['matrix']
    check(bound['exact'] is False and 'lower bound' in bound['warning'],'unmarked estimate')
    equal(bound['condition'],129)
    large=runs['large']['result']['matrix']
    check(large['converged'] and large['iterations']==1, 'large diagonal failed')
    equal(large['x'],[1.]*2048)


INVALID=['sparse([0],[2],[1],2,2)','sparse([0.5],[1],[1],2,2)','sparse([0,1],[1],[1],2,2)',
         'splu(sparse([0],[0],[1],2,2))','spsolve(sparse([0],[0],[1],2,3),[1,2,3],"lu")',
         'krylov(sparse([0],[1],[2],2,2),[1,2],"cg","identity",1e-12,0.0,5)',
         'krylov(sparse([0],[0],[2],1,1),[1],"cg","ilu0",1e-12,0.0,5)',
         'krylov(sparse([0],[0],[2],1,1),[1],"cg","jacobi",0.0,0.0,5)',
         'chol([[1,2],[0,1]])','chol([[1,2],[2,1]])','qr([[1],[2,3]])','cond([[0]])']


def replay(exe):
    args=[str(exe.resolve())]
    version=subprocess.check_output(args+['--version'],text=True).strip()
    check(version=='jmax 0.1.17','use the pinned release')
    with tempfile.TemporaryDirectory() as tmp:
        file=Path(tmp)/'study.jmnb'
        def run(src,options=()):
            file.write_text(json.dumps(dict(schema='jmax.notebook.v1',cells=[dict(type='code',source=src)])))
            return json.loads(subprocess.check_output(args+['notebook',str(file),'--json',*options],text=True))
        runs={}
        for name,src in script_cases().items():
            fresh=run(src,['--fresh'])
            normal=run(src)
            runs[name]={key:fresh[key] for key in ('result','variables')}
            check(all(normal[key]==fresh[key] for key in runs[name]), name+' fresh mismatch')
        for expr in INVALID:
            f=Path(tmp)/'invalid.jm'
            f.write_text(expr)
            p=subprocess.run(args+['run',str(f)],text=True,capture_output=True)
            check(p.returncode>0 and 'error:' in p.stderr.lower() and 'panicked' not in p.stderr,expr)
        for name in ('grid','factors'):
            answer=subprocess.check_output(args+['run',str(ROOT/(name+'.jm'))],text=True)
            check(('converged' if name=='grid' else 'Ill-conditioned') in answer,'native script output')
    return runs


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('exe',type=Path)
    parser.add_argument('--save',type=Path)
    options=parser.parse_args()
    runs=replay(options.exe)
    validate(runs,references())
    if options.save:
        options.save.write_text(json.dumps(runs,allow_nan=False,separators=(',',':'))+'\n')
    print('PASS',len(runs),'matrix studies against Julia and reconstruction checks,',len(INVALID),'rejections',
          hashlib.sha256(options.exe.read_bytes()).hexdigest())

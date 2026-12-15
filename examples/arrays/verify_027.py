"""Repeat the column-major study on JMax 0.1.27. Python 3.11+, standard library."""
import argparse
import hashlib
import json
import math
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def references():
    version, *rows = (ROOT/'reference.csv').read_text().splitlines()
    check(version=='Julia 1.11.9', 'wrong Julia version')
    data = {}
    for row in rows:
        name, dims, vals = row.split(';')
        shape = list(map(int,dims.split(','))) if dims else []
        values = list(map(float,vals.split(','))) if vals else []
        check(name not in data and math.prod(shape)==len(values), 'invalid reference '+name)
        data[name] = dict(order='column-major', shape=shape, ndims=len(shape), values=values)
    return data


def script_cases():
    base = (ROOT/'bands.jm').read_text()
    cases = {'bands':base}
    for rank in range(1,7):
        dims = [3 if i==1 else 2 for i in range(rank)]
        n = math.prod(dims)
        src = f'let a = reshape(linspace(1,{n},{n}),{dims})\n'
        for op,expr in {
            'reshape':'a', 'permute':f'permute(a,{list(reversed(range(rank)))})',
            'broadcast':'a + [1,10]', 'sum':f'sum(a,{list(range(0,rank,2))})',
            'mask':'mask(a,broadcast(">=",a,2))',
        }.items():
            cases[op+str(rank)] = src+expr
    p = base.split('# %% One')[0]
    cases.update(
        rankzero='reshape([7],[])', matrix='reshape([[1,2,3],[4,5,6]],[3,2])',
        outer='reshape([1,2],[2,1]) ./ reshape([2,4,8],[1,3])',
        middle='reshape(linspace(1,8,8),[2,1,4]) - reshape([1,2,3],[1,3])',
        rightscalar='reshape(linspace(1,6,6),[2,3]) * 3',
        leftscalar='broadcast("^",2,reshape([1,2,3,4],[2,2]))',
        empty='reshape([],[0,1,3]) + reshape([0,0],[1,2])',
        emptysum='sum(reshape([],[0,3]),[0])', emptyprod='prod(reshape([],[3,0]),[1])',
        emptymask=p+'mask(power,broadcast("<",power,0))',
        strides=p+'power[::-1,1,0:2]', minimum=p+'reduce_axes("min",power,[0,2])',
        maximum=p+'reduce_axes("max",power,[1,2])', product=p+'prod(power,[2])',
        maskaxis=p+'mask_axis(power,1,[0,1,0,1])', rank16=f'reshape([1,2],{[2]+[1]*15})')
    return cases


INVALID = ['reshape([1,2],[3])','reshape([2],[1.5])','reshape([2],[-1])',
           'reshape([],[0,262144,262144])',f'reshape([1],{[1]*17})',
           'permute(reshape([3],[1,1]),[0,0])','permute([1,2],[1])',
           'mask([1,2],[1,2])','mask(reshape([1,2],[1,2]),[0,1])','mask_axis([1],1,[1])',
           'broadcast("+",reshape([1,2,3,4,5,6],[2,3]),[10,20,30])',
           'broadcast("+",reshape(linspace(1,1024,1024),[1,1024]),linspace(1,1024,1024))',
           'broadcast("/",[1,2],0)','mean(reshape([],[0,2]),[0])',
           'sum(reshape([1],[1]),[0,0])','sum(reshape([1],[1]),[2])',
           'let a = reshape([3],[1,1])\na[0]','let a = reshape([3],[1,1])\na[:,1]',
           'let a = reshape([3],[1,1])\na[::0,0]']


def validate(runs,ref):
    check(set(runs)==set(script_cases()),'missing script')
    results = {k:v['result'] for k,v in runs.items() if k!='bands'}
    for var in runs['bands']['variables']:
        if var['type']=='ndarray':
            results[var['name']]=var
    check(runs['bands']['result']['array']==results['calibrated']['array'], 'wrong final array')
    check(set(results)==set(ref), 'different result names')
    for name,expected in ref.items():
        result=results[name]
        check(result['type']=='ndarray' and result['array']==expected, name+' differs from Julia')
        check(all(type(x) in (float,int) and math.isfinite(x) for x in result['array']['values']),name)


def replay(exe):
    args=[str(exe.resolve())]
    version=subprocess.check_output(args+['--version'],text=True).strip()
    check(version=='jmax 0.1.27','use the pinned release')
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
        for name in ('bands',):
            answer=subprocess.check_output(args+['run',str(ROOT/(name+'.jm'))],text=True)
            check('column-major' in answer,'native script output')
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
    print('PASS',len(runs),'array scripts against Julia,',len(INVALID),'rejections',
          hashlib.sha256(options.exe.read_bytes()).hexdigest())

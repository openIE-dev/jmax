"""Finite CPU fixtures for the 40 CLI names outside the manual and CLI guide replays."""
from pathlib import Path
import json, os, sys, hashlib, tempfile, subprocess, shlex, re, shutil, math
root=Path(__file__).resolve().parent
exe=Path(sys.argv[1]).resolve()
def write(file,body):
    Path(file).write_text(body)
def main():
    write('a','1 2 3 4 5 6 7 8\n')
    write('b','2 3 4 6 7 8 9 11\n')
    write('m','2 1\n1 3\n')
    write('rhs','5 10\n')
    write('x','0 1\n1 2\n2 3\n3 6\n4 5\n')
    write('y','0 2\n1 4\n2 6\n3 8\n4 10\n')
    write('t',''.join(f'{i} {i*i} {i%4}\n' for i in range(1,35)))
    write('lin','{"op":"eigh","a":[[2,1],[1,3]]}')
    write('lp.txt','3 2\n1 1 4\n1 0 2\n0 1 3\n')
    write('qp.txt','G\n2 0\n0 2\na\n0 0\nC\n1 1\nd\n2\n')
    write('kernel.jmax','fn main() -> float:\n  6.0 * 7.0\n')
    for f in ('lm-example.json','glm-example.json','ridge.json'):
        write(f,(root/f).read_text())
    cases={
     'animate':'x y --frames 3 --out-dir anim', 'anova':'a b','biquad':'a --fc 0.1','chart':'line x --out line.svg',
     'det':'m','eig':'m','emit':'onnx kernel.jmax --output model.onnx','export':'kernel.jmax --format svg --output program.svg',
     'fft':'a','friedman':'t','glm':'glm-example.json','hessian':'x^2*y+sin(x) 1.3 0.7','ingest':'onnx model.onnx --output model.json',
     'inverse':'--n 8 --iters 2','learn':'ridge.json','levene':'a b','linalg':'lin','linsolve':'m rhs','lm':'lm-example.json',
     'lp':'lp.txt','pinv':'m','project':'t --method pca --out proj.txt','qp':'qp.txt','rank':'m',
     'sample':'normal 0 1 -n 5 --seed 42','scalar':'sin(x) --at 0 --json','session':'','splom':'t --methods pca --out-dir spl',
     'stats':'a','svd':'m','thermo':'--nx 6 --ny 4','transient':'--nx 6 --ny 4 --steps 2',
     'ttest':'a b','unsteady':'--n 6 --steps 2','wilcoxon':'a b'}
    for c in ['heat3d','modal3d','stokes3d','stress3d','topopt3d']:
        cases[c]='--nx 4 --ny 3 --nz 3'+(' --iters 2' if c=='topopt3d' else '')
    cases['splom'] = 't --methods pca,random --out-dir spl'
    expected = dict(animate='wrote 3 frames', anova='one-way ANOVA', biquad='y[0] = 0.067452', chart='wrote line',
        det='det = 5',eig='1.38196601',emit='emitted onnx',export='exported program.svg',fft='bin 0 36.000000',
        friedman='Q = 65.0462',glm='coefficients',hessian='2.6000',ingest='ingested onnx',inverse='inverse design',
        learn='jmax.learn.v1',levene='F = 0.5000',linalg='jmax.linalg.v1',linsolve='1.00000000 3.00000000',lm='coefficients',
        lp='objective = 10.00',pinv='pseudoinverse',project='projected pca',qp='x1 = 1.000000 x2 = 1.000000',
        rank='= 2',sample='seed 42',scalar='"value":0.0',session='42',splom='2 panels',stats='mean = 4.5',
        svd='singular values',thermo='35 nodes',transient='2 steps',ttest='Welch two-sample',unsteady='2 steps',
        wilcoxon='W = 0.0',heat3d='216 tets',modal3d='mode 1',stokes3d='max speed',stress3d='max displacement',
        topopt3d='volume fraction')
    records={}
    for name,args in cases.items():
        p=subprocess.run([exe,name,*shlex.split(args),*(['--pkg',str(root/'pkg')] if name=='splom' else [])],input=b'6*7\n' if name=='session' else b'',
                         cwd=os.getcwd(),env=dict(PATH='',HOME=os.getcwd(),TMPDIR=os.getcwd(),NO_COLOR='1',RAYON_NUM_THREADS='1',JMAX_TOOL_CHILD='1'),
                         capture_output=True,timeout=20)
        text=(p.stdout+p.stderr).decode(errors='replace').strip()
        value=" ".join(text.split())
        if value.startswith("error") or p.returncode or expected[name] not in value or re.search(r"\b(nan|inf|failed)\b",value,re.I):
            raise RuntimeError(name,p.returncode,value[:240])
        if name in ("linalg","lm","glm","scalar","learn"):
            obj=json.loads(p.stdout)
            if name=='linalg':
                assert all(math.isclose(a,b,rel_tol=1e-10) for a,b in zip(obj['values'],[(5-math.sqrt(5))/2,(5+math.sqrt(5))/2],strict=True))
            if name in ('lm','glm'):
                assert all(math.isfinite(x) for x in obj['coefficients'])
        records[name]=dict(argv=shlex.split(args),expected=expected[name],exit=p.returncode)
    for f in ['model.onnx','model.json','program.svg','line.svg','spl/index.html','spl/splom.json',
              'spl/pkg/jmax_viz_web.js','spl/pkg/jmax_viz_web_bg.wasm','proj.txt','anim/frame_002.svg']:
        assert Path(f).stat().st_size > 0
    assert len(json.loads(Path('spl/splom.json').read_text())['views'])==2
    assert len(Path('proj.txt').read_text().splitlines())==34
    assert json.loads(Path('model.json').read_text())
    for svg in Path().rglob('*.svg'):
        assert '<svg' in svg.read_text()
    shutil.copytree('spl',root/'viewer',dirs_exist_ok=True)
    records=dict(binary=hashlib.sha256(exe.read_bytes()).hexdigest(),cases=records)
    print(json.dumps(records,indent=2))
if not __debug__:
    raise ValueError("Assertions required")
with tempfile.TemporaryDirectory() as d:
    os.chdir(d)
    main()

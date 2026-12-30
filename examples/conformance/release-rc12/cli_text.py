"""Replay labelled text examples from the CLI chapter, never executing shell text."""
import hashlib, json, math, os, re, shlex, subprocess, sys, tempfile
from pathlib import Path
if not __debug__: raise ValueError("enable assertions")
exe=Path(sys.argv[1]).resolve()
lean=Path(sys.argv[2]).resolve()
doc=Path("docs/src/reference/cli.md").read_text()
examples=list(re.finditer(r"(?ms)^\x60{3}text\n(.+?)^\x60{3}",doc))
assert len(examples)==30,len(examples)
def digest(x):return hashlib.sha256(x).hexdigest()
results=[]
for block in examples:
    text=block[1]
    with tempfile.TemporaryDirectory() as home:
        d=Path(home)
        def write(name,value):
            (d/name).write_text(value)
        for name in ['kernel.jmax','fit_model.jmax']:write(name,'fn main() -> float:\n  6.0 * 7.0\n')
        write('dashboard.jmax','let v = [1,4,2,3]\nplot bar v, title="demo"\n')
        write('problem.txt','3 2\n1 1 4\n1 0 2\n0 1 3\n')
        write('sym.txt','2 1\n1 2\n')
        write('m.txt','4 2\n1 3\n')
        write('sig.txt',''.join(f'{math.sin(i*math.pi/4)}\n' for i in range(64)))
        for i,n in enumerate(['data','a','b','g1','g2','g3']):
            write(n+'.txt',' '.join(str(x+i) for x in [1,2,4,6,9])+'\n')
        write('sales.csv','city,revenue\nNY,120\nLA,200\nNY,90\n')
        write('cities.csv','city,revenue\nNY,120\nLA,200\n')
        if text.startswith('let A'):
            write('matrix.jm',text)
            line='jmax run matrix.jm'
        elif text.startswith('→'):
            line=next(row.split("`")[1] for row in reversed(doc[:block.start()].splitlines()) if row.startswith("### `jmax eval"))
        else:
            line=text.split('→')[0].strip()
        words=shlex.split(line)
        assert words[0]=='jmax' and words[1] in ('run eval plot emit verify grad hessian minimize root fit lp ode eig det linsolve fft spectrogram biquad stats sample ttest anova df convert').split(),line
        if words[1]=='linsolve':
            write('A.txt','2 1\n1 3\n')
            write('b.txt','5 10\n')
        write('data.csv',''.join(f'{i},{2*math.exp(.25*i)}\n' for i in range(5)) if words[1]=='fit' else 'x,y\n1,2\n3,4\n')
        p=subprocess.run([exe,*words[1:]],cwd=d,capture_output=True,timeout=45,
             env=dict(PATH=str(lean.parent),HOME=home,TMPDIR=home,NO_COLOR="1"))
        out=(p.stdout+p.stderr).decode().replace(home,'.')
        ok=p.returncode==0 and not re.search(r'(?im)^\s*error|panicked|\bnan\b',out) and bool(out.strip() or (d/'plot_0.svg').exists())
        print(line,p.returncode,out[:128].replace('\n',' '),file=sys.stderr)
        # Each entry corresponds to one reviewed text block in chapter order.
        markers=[
            ['[[7.0, 10.0], [15.0, 22.0]]'],['17.000000','39.000000'],['42.0'],
            ['plot_0.svg'],['kernel.wgsl'],['1 + x^2 + 2*x'],['1/3*x^3'],['x = 1','x = -1'],
            ['CAS residual = "0"', 'Lean "verified"'],['2.087498','1.69'],['0.4364','2.6000'],
            ['x = 0.99999','y = 0.99999'],['0.7390851'],['converged','a = ','b = '],
            ['objective = 10.000000'],['backward-euler','200 steps'],['3.00000000','1.00000000'],
            ['det = 10'],['1.00000000','3.00000000'],['64 bins','32.000000'],['7 frames','9 bins','peak bin   2'],
            ['lowpass biquad','0.047696'],['4.4','3.209361'],['seed 42','0.414720'],
            ['-0.4927','0.635485'],['3 groups','7.400000','9.400000'],['2 rows','2 columns','NY','LA'],
            ['NY','210'],['data.parquet'],['16.666666']
        ][len(results)]
        assert all(m in out for m in markers),(line,markers,out[:200])
        if words[1]=='plot':assert '<svg' in (d/'plot_0.svg').read_text()
        if words[1]=='emit':assert (d/'kernel.wgsl').stat().st_size>0
        if '--to-parquet' in words:
            data=(d/'data.parquet').read_bytes()
            assert data[:4]==data[-4:]==b'PAR1'
        results.append(dict(command=line,block=digest(text.encode()),exit=p.returncode,success=ok,expected=markers,output=digest(out.encode())))
print(json.dumps(dict(binary=digest(exe.read_bytes()),cases=results),indent=2))
assert all(r['success'] for r in results)

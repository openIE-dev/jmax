"""Exercise a built JMax against Rscript and octave-cli with stdlib Python 3.11+."""
import json
import math
import pathlib
import subprocess
import sys
import tempfile

binary = pathlib.Path(sys.argv[1]).resolve()
datasets = [[1., 2., 3.], [7., 1., 3., 2.], [-3.5, 2.5, 7., -12.], [1.5, 1.5, 1.5],
            [float(i*i % 41) - 10 for i in range(143)], [0.1, 0.01, 0.001, 0.0001, 0.00001]]
stats = dict(mean="mean", median="median", sum="sum", std="sd", var="var")
r_commands = []
octave_commands = []
expressions = []
for xs in datasets:
    data = ','.join(map(str, xs))
    for op, r_op in stats.items():
        expressions.append(f"{op}([{data}])")
        r_commands.append(f'cat(sprintf("%.17g\\n", {r_op}(c({data}))))')
        octave_commands.append(f'printf("%.17g\\n", {op}([{data}]));')
# GNU Octave uses a complex FFT. Compare its magnitude with JMax's real spectrum.
for n in (4, 8, 16, 32, 64):
    data = ','.join(str((i*i+3*i+1) % 11 - 5) for i in range(n))
    expressions.append(f"fft([{data}])")
    octave_commands.append(f'printf("%.17g ", abs(fft([{data}])));printf("\\n");')
for n in (2, 3, 4, 5):
    rows = [[float(i + j + (9 if i == j else 0)) for j in range(n)] for i in range(n)]
    a = ';'.join(','.join(map(str, row)) for row in rows)
    b = ','.join(str(i + 1) for i in range(n))
    expressions.append(f"solve({json.dumps(rows)},[{b}])")
    octave_commands.append(f'printf("%.17g ", [{a}] \\ [{b}]\');printf("\\n");')

def output(cmd):
    return subprocess.check_output(cmd, text=True, timeout=60).strip()

def check(name, records):
    assert len(records) == (len(r_commands) if name == 'R' else len(expressions))
    worst = 0.0
    for expr, record in zip(expressions, records):
        expected = list(map(float, record.split()))
        actual = values[expr]
        assert len(expected) == len(actual), (expr, expected, actual)
        for x, y in zip(expected, actual):
            assert math.isclose(x, y, rel_tol=1e-10, abs_tol=1e-10), (expr, x, y)
            worst = max(worst, abs(x-y) / max(1.0, abs(x)))
    print(f"PASS {name} {len(records)}/{len(records)} cases, maximum scaled absolute error {worst:.4g}")

print(output([binary,'--version']))
print(output(['Rscript','--version']))
print(output(['octave-cli','--version']).splitlines()[0])
values = {}
with tempfile.TemporaryDirectory() as temp:
    study = pathlib.Path(temp)/'reference.jm'
    for expression in expressions:
        study.write_text(expression+'\n')
        value = json.loads(output([binary,'run',study]))
        values[expression] = value if isinstance(value, list) else [value]
check('R', output(['Rscript','--vanilla','-e',';'.join(r_commands)]).splitlines())
check('Octave', output(['octave-cli','-qf','--eval','\n'.join(octave_commands)]).splitlines())

# Independent selection fixtures. Supply the equivalent Octave expressions
# explicitly, so a bug in index conversion cannot affect both sides.
vector = [2., 5., 11., 17., 23.]
matrix = [[2., 3., 5., 7.], [11., 13., 17., 19.], [23., 29., 31., 37.]]
selections = [
    (vector, '[:]', 'x(1:end)', 'vector'),
    (vector, '[1:4:2]', 'x(2:2:4)', 'vector'),
    (vector, '[::-2]', 'x(end:-2:1)', 'vector'),
    (vector, '[:3]', 'x(1:3)', 'vector'),
    (vector, '[-2:]', 'x(end-1:end)', 'vector'),
    (vector, '[2:1]', 'x(3:2)', 'vector'),
    (vector, '[-1]', 'x(end)', 'scalar'),
    (matrix, '[1]', 'A(2,:)', 'vector'),
    (matrix, '[:,2]', 'A(:,3)', 'vector'),
    (matrix, '[1,:]', 'A(2,:)', 'vector'),
    (matrix, '[-1,-2]', 'A(end,end-1)', 'scalar'),
    (matrix, '[1:2,1:2]', 'A(2:2,2:2)', 'matrix'),
    (matrix, '[::2,1:]', 'A(1:2:end,2:end)', 'matrix'),
    (matrix, '[::-1,::-2]', 'A(end:-1:1,end:-2:1)', 'matrix'),
    (matrix, '[1:,0:2]', 'A(2:end,1:2)', 'matrix'),
    (matrix, '[1:2,:]', 'A(2:2,:)', 'matrix'),
    (matrix, '[:,1:2]', 'A(:,2:2)', 'matrix'),
    (matrix, '[:0,:]', 'A(1:0,:)', 'matrix'),
    (matrix, '[:,0:0]', 'A(:,1:0)', 'matrix'),
]
commands = ['x = [2,5,11,17,23]; A = [2,3,5,7;11,13,17,19;23,29,31,37];']
for _, _, expr, _ in selections:
    commands.append(f'B = {expr}; printf("%d %d ",rows(B),columns(B)); '
                    'printf("%.17g ",transpose(B)); printf("\\n");')
records = output(['octave-cli','-qf','--eval','\n'.join(commands)]).splitlines()
with tempfile.TemporaryDirectory() as temp:
    study = pathlib.Path(temp)/'index.jm'
    for case, line in zip(selections, records, strict=True):
        data, suffix, expr, rank = case
        r, c, *entries = line.split()
        r, c = int(r), int(c)
        flat = list(map(float, entries))
        assert len(flat) == r*c
        if rank == 'matrix':
            expected = [flat[i*c:(i+1)*c] for i in range(r)]
        elif rank == 'scalar':
            assert (r,c) == (1,1)
            expected = flat[0]
        else:
            assert 1 in (r,c) or not flat
            expected = flat
        source = json.dumps(data) + suffix
        study.write_text(source + '\n')
        actual = json.loads(output([binary,'run',study]))
        assert actual == expected, (source, expr, expected, actual)
        if data is vector:
            assert json.loads(output([binary,'eval',source])) == expected
print(f"PASS Octave selections {len(records)}/{len(selections)} exact values and nested shapes")

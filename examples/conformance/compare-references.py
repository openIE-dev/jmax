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

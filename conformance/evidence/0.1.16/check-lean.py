"""Check fixed polynomial claims using both the JMax CLI and direct Lean replay."""
import ast
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

if not __debug__:
    raise SystemExit('Run without Python optimization to enable proof checks.')
jmax = Path(sys.argv[1]).resolve()
lean = shutil.which('lean')
if lean is None:
    raise SystemExit('Lean 4 is required. No proof receipts generated.')
dest = Path(sys.argv[2])
cases = [
    (True, 'x == x'),
    (True, 'x+1 == 1+x'),
    (True, 'a*b == b*a'),
    (True, 'x*(y+z) == x*y+x*z'),
    (True, '(x+1)^2 == x^2+2*x+1'),
    (True, '(x-y)*(x+y) == x^2-y^2'),
    (False, 'x+1 == x+2'),
    (False, 'a*b == a+b'),
    (False, 'x*(y+z) == x*y+z'),
    (False, '(x+1)^2 == x^2+1'),
    (False, '(x-y)*(x+y) == x^2+y^2'),
    (False, 'x^2 == x'),
]

def sha(b):
    return hashlib.sha256(b).hexdigest()

def run(*args, cwd=None):
    return subprocess.run(args, capture_output=True, text=True, timeout=45, cwd=cwd)

def version(binary):
    result = run(binary, '--version')
    if result.returncode or not result.stdout.strip():
        raise RuntimeError(result.stderr)
    return result.stdout.strip()

def polynomial(node, env):
    if isinstance(node, ast.Name):
        return env[node.id]
    if isinstance(node, ast.Constant) and type(node.value) is int:
        return node.value
    if isinstance(node, ast.BinOp):
        a, b = polynomial(node.left, env), polynomial(node.right, env)
        if isinstance(node.op, ast.Add): return a+b
        if isinstance(node.op, ast.Sub): return a-b
        if isinstance(node.op, ast.Mult): return a*b
        if isinstance(node.op, ast.Pow): return a**b
    raise ValueError('Outside the fixed corpus')

def checked(expected, claim, folder):
    result = run(jmax, 'reason', claim, '--lean', cwd=folder)
    packet = json.loads(result.stdout)
    proof = packet['lean']
    theorem, source = proof['theorem'], proof['source']
    assert packet['input'] == claim and packet['schema'] == 'jmax.reason.v1'
    assert source == f'import Std\n{theorem} := by first | rfl | grind\n#print axioms jmax_claim\n'
    assert re.fullmatch(r'theorem jmax_claim \{R : Type\} \[Lean\.Grind\.CommRing R\] [v0-9R ()+*=^:-]+', theorem)
    # Parse the original claim and generated statement independently. Preserve
    # order, powers and parentheses instead of comparing simplified residuals.
    variables = sorted(set(re.findall(r'[a-z]', claim)))
    bindings = {v:f'v{i}' for i,v in enumerate(variables)}
    assert bindings == proof['bindings']
    prefix = 'theorem jmax_claim {R : Type} [Lean.Grind.CommRing R] ('+' '.join(bindings.values())+' : R) : ('
    assert theorem.startswith(prefix)
    parts = theorem[len(prefix):].split(' : R) = ')
    assert len(parts) == 2
    terms = [ast.parse(e.strip().replace('^','**'),mode='eval').body for e in claim.split('==')]
    for original, rendered in zip(claim.split('=='), parts, strict=True):
        renamed = re.sub(r'[a-z]',lambda m:bindings[m[0]], original.strip())
        parse = lambda s:ast.dump(ast.parse(s.replace('^','**'),mode='eval'))
        assert parse(renamed)==parse(rendered), (claim,theorem)
    src = folder/'Claim.lean'
    src.write_text(source)
    check = run(lean,'-DwarningAsError=true','Claim.lean',cwd=folder)
    report = check.stdout+check.stderr
    witness = packet.get('counterexample')
    axioms = None
    if expected:
        assert result.returncode==check.returncode==0, (claim,packet,report)
        receipt = proof['receipt']
        assert proof['status']=='verified' and receipt['verified'] is True
        assert receipt['verifier_name']=='lean-cli' and witness is None
        found = re.search(r"depends on axioms:\s*\[([^\]]*)\]", report)
        if found:
            axioms = [x.strip() for x in found[1].split(',') if x.strip()]
        else:
            assert "does not depend on any axioms" in report, report
            axioms = []
        assert set(axioms) <= {'propext','Classical.choice','Quot.sound'}, report
    else:
        # Rejection alone never constitutes a counterexample. Independently
        # substitute the exact integer assignment into the two original ASTs.
        assert result.returncode==1 and proof['status']=='not_run' and witness
        assert check.returncode==1 and ('grind' in report or 'unsolved goals' in report), report
        lhs,rhs = [polynomial(term,witness['assignment']) for term in terms]
        assert lhs==witness['lhs'] and rhs==witness['rhs'] and lhs!=rhs
    return dict(input=claim,input_sha256=sha(claim.encode()),theorem=theorem,source=source,
                source_sha256=sha(source.encode()),bindings=bindings,
                verdict='verified' if expected else 'counterexample',axioms=axioms,
                witness=witness,cli_status=proof['status'],cli_exit=result.returncode,
                lean_exit=check.returncode,lean_output_sha256=sha(report.encode()),
                lean_diagnostics=report if expected else report.splitlines()[0])

record = dict(lean=version(lean),jmax=version(jmax),binary_sha256=sha(jmax.read_bytes()),
              flags=['-DwarningAsError=true'],claims=[])
print(record['lean'],flush=True)
with tempfile.TemporaryDirectory() as folder:
    for expected,claim in cases:
        row = checked(expected,claim,Path(folder))
        record['claims'].append(row)
        print(row['verdict'],claim,row['axioms'],flush=True)
dest.write_text(json.dumps(record,indent=2,ensure_ascii=False)+'\n')
print('PASS Lean replay 6 checked theorems and 6 independently validated counterexamples')

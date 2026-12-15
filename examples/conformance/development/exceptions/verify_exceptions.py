"""Run the A03 controls against a release executable. Python 3.10+, no packages."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

base=Path(__file__).resolve().parent
exe=Path(sys.argv[1]).resolve()
version=subprocess.check_output([exe,'--version'], text=True).strip()
if version != 'jmax 0.1.32':
    raise ValueError(version)
count=0

def case(source, expected):
    global count
    with tempfile.TemporaryDirectory() as root:
        script=Path(root)/'case.jm'
        script.write_text(source,encoding='utf8')
        p=subprocess.run([exe, 'run', script], capture_output=True, encoding='utf8', timeout=20)
    if isinstance(expected,tuple):
        if p.returncode!=1 or p.stdout.strip():
            raise ValueError((source,p.returncode,p.stdout,p.stderr))
        detail=p.stderr
        for part in expected:
            if part not in detail:
                raise ValueError((source,part,p.stderr))
            detail=detail.split(part,1)[1]
    elif p.returncode or json.loads(p.stdout)!=expected:
        raise ValueError((source,expected,p.stdout,p.stderr))
    count+=1

def read(name):
    return (base/(name+'.jm')).read_text(encoding='utf8')

case(read('ratio'),('Assertion failed in ratio at 2:3','positive'))
case(read('valid'),4)
case(read('diagnostics'),('Assertion failed in validate at 2:3','nonpositive power',
                          'called from adjust at 6:10','called from script at 8:1'))
case(read('recover'),[0,2,4,10])
case(read('recover').replace('adjust(-1.0)','adjust(2.0)'),[1,99,2.5,10])
case(read('lexical'),[10,6,4,42,7,120])
case('try:\n  raise "failed"\ncatch issue:\n  raise issue',('failed','script at 2:3','script at 4:3'))
case('let mut a = 3.0\ntry:\n  a = 12.0\n  raise "failed"\ncatch:\n  a += 1.0\na',4)
case('let invalid = 12 % 0\ntry:\n  invalid\ncatch:\n  invalid',('division by zero',))
case('try:\n  12 % 0\ncatch:\n  4',4)
case('try:\n  assert 1\n  1.0\ncatch:\n  42.0',('expected a boolean',))
case('try:\n  sum(i for i in 1..=2000001)\ncatch:\n  42',('Iteration budget exceeded',))
case('fn recurse(n: i64) -> i64:\n  return recurse(n+1)\ntry:\n  recurse(0)\ncatch:\n  2',('call depth exceeded',))
case('let x = 12.0\nlet f = |x| |y| x*y\nf(3.0)(2.0)',6)
case('let mut gain = 2.0\nlet f = |x| x*gain\ngain = 5.0\nf(3.0)',6)
case('try:\n  2.0\ncatch msg:\n  4.0\nmsg',('msg',))
case(read('recover'),[0,2,4,10])
print('PASS exceptions',count,'cases, stack locations, lexical capture, recursion, rollback and recovery')

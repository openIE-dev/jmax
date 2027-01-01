"""Revalidate fixed inputs against fresh files, ignoring the retained older installed column."""
from pathlib import Path
import json, subprocess,sys,tempfile,shutil
from rf import evaluate
root=Path(__file__).resolve().parents[3]
data=root/'conformance/evidence/session-rc15'
s=data/'studies'
examples=root/'examples/conformance/survival-v1'
def check(cwd,*args):
    subprocess.run([sys.executable,'-B',*args],cwd=cwd,check=True)
check(examples,'verify.py','--native',s/'native.json','--browser',s/'browser.json',
      '--Julia',s/'julia.txt','--Octave',s/'octave.txt','--R',s/'r.txt','--MATLAB',s/'matlab.txt')
with tempfile.TemporaryDirectory() as td:
    shutil.copy(examples/'verify_cohorts.py',td)
    check(td,'verify_cohorts.py',s/'linux.json',s/'web.json',s/'reference.txt')
print('PASS numeric-and-cohorts')
check(s,Path(__file__).resolve().with_name('feedback.py'),'sampled','sampled.csv','sampled-events.csv','--simulink','simulink.csv')
print('PASS feedback')
(s/'tolerance.json').write_text(json.dumps(evaluate(s),indent=2,allow_nan=False)+'\n')
print('PASS rf-tolerance')

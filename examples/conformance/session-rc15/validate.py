"""Exercise the original 100-entry installer controls with each launcher policy."""
from pathlib import Path
import subprocess,sys
root=Path.cwd()
for mode in ('shared','pin'):
    guard=Path('guard.py').read_text()
    previous="p=subprocess.run([sys.executable,'-I',installer,*args],input=stdin,capture_output=True,"
    assert guard.count(previous)==1 and __debug__
    adjusted=guard.replace(previous, """cmd=[installer,*args] if args[0]!='run' else [here/'interactive.py',*PIN,*args[1:]]
        p=subprocess.run([sys.executable,'-I',*cmd],input=stdin,capture_output=True,""".replace('*PIN', "*['--pin']" if mode=='pin' else '*[]'))
    Path('validation.py').write_text(adjusted)
    receipt=subprocess.check_output([sys.executable,'-B','validation.py','linux.tar'],timeout=200)
    Path(mode+'.json').write_bytes(receipt)
    print('PASS',mode,receipt.decode().strip(),flush=True)

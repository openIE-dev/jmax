from pathlib import Path
import json,hashlib,sys,subprocess
from check import replay
kind=sys.argv[1]
folder=Path(sys.argv[2])
original=json.loads(Path(kind+'.json').read_text())
binary=folder/'jmax'
if hashlib.sha256(binary.read_bytes()).hexdigest()!=original['binary']: raise ValueError(kind)
print('PASS binary',kind,original['binary'])
if (folder/'result.json').exists():
    saved=json.loads((folder/'result.json').read_text())
    replay(saved)
    if saved!=original: raise ValueError('saved result differed')
    print('PASS archived report',kind)
subprocess.run([sys.executable,'-B','native.py',binary,kind,'fresh.json'],check=True)
fresh=json.loads(Path('fresh.json').read_text())
replay(fresh)
if fresh['binary']!=original['binary'] or fresh['platform']!=original['platform']:raise ValueError('target')
print('PASS device',kind,'exact',fresh==original)

"""Run real, fresh notebooks. Pass an executable and the two fixed case files."""
from pathlib import Path
import json, sys, subprocess, tempfile
exe = Path(sys.argv[1]).resolve()
results = {}
with tempfile.TemporaryDirectory() as d:
    for f in sys.argv[2:]:
        for k,case in json.loads(Path(f).read_text()).items():
            p = Path(d)/'sample.jmnb'
            p.write_text(json.dumps(dict(schema='jmax.notebook.v1', cells=[
                dict(type='code',source=case['input'])])))
            record = subprocess.run([exe,'notebook',p,'--fresh','--json'],
                capture_output=True, text=True,timeout=20)
            result = json.loads(record.stdout) if record.stdout.strip() else {}
            results[k] = (result['result']['numeric'] if result.get('ok')
                          else dict(error=result.get('error',record.stderr[:180])))
print(json.dumps(results))

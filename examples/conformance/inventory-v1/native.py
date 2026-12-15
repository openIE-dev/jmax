"""Replay trusted fixed inputs only. A zero exit alone does not earn support."""
from pathlib import Path
import json,subprocess,tempfile,sys
exe=Path(sys.argv[1]).resolve()
out={}
for name,test in json.loads(Path("result/controls.json").read_text()).items():
    text=test['input']
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/"case.jmnb"
        p.write_text(json.dumps(dict(schema="jmax.notebook.v1",cells=[dict(type="code",source=text)])))
        r=subprocess.run([exe,"notebook",p.name,"--fresh","--json"],cwd=d,capture_output=True,text=True,timeout=8)
        doc=json.loads(r.stdout) if r.stdout else {"ok":False,"error":r.stderr.strip()}
        row=doc.get("result") or {}
        out[name]=dict(numeric=row.get("numeric"),value=row.get("value"),type=row.get("type")) if doc["ok"] else dict(error=doc["error"])
Path("result/native.json").write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")

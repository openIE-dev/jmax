"""Demonstrate rejection on a changed copy of the measured run."""
import json, subprocess, sys
from pathlib import Path
import tempfile
from copy import deepcopy

def run(raw):
    with tempfile.TemporaryDirectory() as tmp:
        file=Path(tmp)/"copy.json"
        file.write_text(json.dumps(raw))
        cmd=[sys.executable, Path(__file__).with_name("gate.py"),file]
        return subprocess.run(cmd,capture_output=True,text=True,timeout=20)

log=json.loads(Path(sys.argv[1]).read_text())
reports={}
for case in ["unmodified","slow_delivery","missing_octave","incorrect_result"]:
    trial=deepcopy(log)
    if case=="slow_delivery":
        for b in trial["blocks"]:
            if b["role"]=="candidate" and b["task"]=="delivery":
                for r in b["requests"][4:]:
                    r[2]*=2
    if case=="missing_octave":
        trial["blocks"]=[b for b in trial["blocks"] if b["role"]!="octave"]
    if case=="incorrect_result":
        trial["blocks"][0]["requests"][0][1]+=1.0
    p=run(trial)
    result=json.loads(p.stdout) if p.stdout else {}
    reports[case]=dict(exit=p.returncode,regressions=result.get("regressions"),error=p.stderr.splitlines()[-1:] or [])
    if (case=="unmodified") != (p.returncode==0):
        raise ValueError(reports)
if ["delivery","warm_ns"] not in reports["slow_delivery"]["regressions"]:
    raise ValueError(reports)
print(json.dumps(reports,indent=2,sort_keys=True))

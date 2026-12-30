"""Generate reviewed command argument shapes from the manual and qualification receipts."""
from pathlib import Path
import json,sys,shlex,runpy
root=Path(__file__).resolve().parents[3]
manual=root/"examples/conformance/manual-v1"
sys.path.insert(0,str(manual))
data=root/"conformance/evidence/release-rc12/linux"
rows={}
for _,args,_ in runpy.run_path(str(manual/"replay.py"))["cases"]():
    rows.setdefault(args[0] if args else "repl",args)
for row in json.loads((data/"notebook-rc5-cli_guide.txt").read_text())["cases"]:
    args=shlex.split(row["command"])[1:]
    if ">" in args:args=args[:args.index(">")]
    rows.setdefault(args[0],args)
for name,r in json.loads((data/"fixtures.json").read_text())["cases"].items():
    rows.setdefault(name,[name,*r["argv"]])
print(json.dumps(rows,indent=2,sort_keys=True))

"""Run the frozen workloads through actual native notebook and WASM engines."""
from pathlib import Path
import hashlib,json,subprocess,sys,tempfile
from check import validate

here = Path(__file__).resolve().parent
controls,exe,bindings,wasm,output = [Path(x).resolve() for x in sys.argv[1:]]
if hashlib.sha256(controls.read_bytes()).hexdigest()!="dd7f66ba1825800d37c75e527fee9ed98eb02ffa32bff419bd99e0506e01bbdb":
    raise ValueError("unrecognized source inputs")
cases=json.loads(controls.read_bytes())
sources={k:case["input"] for k,case in cases.items()}
receiver=json.loads((here/"receiver.jmnb").read_bytes())
sources["receiver"]=receiver["cells"][1]["source"]
native={}
with tempfile.TemporaryDirectory() as wd:
    for name,source in sources.items():
        path=Path(wd)/"study.jmnb"
        path.write_text(json.dumps(receiver if name=="receiver" else
            {"schema":"jmax.notebook.v1","cells":[{"type":"code","source":source}]}))
        raw=subprocess.check_output([exe,"notebook",path.name,"--fresh","--json"],
                                    text=True,cwd=wd,timeout=12)
        result=json.loads(raw)
        if not result["ok"]:
            raise ValueError((name,result))
        native[name]=result["result"]["numeric"]
browser=json.loads(subprocess.check_output(["node",here/"browser.mjs",bindings,wasm],
                     input=json.dumps(sources),text=True,timeout=60))
report={"sha256":{k:hashlib.sha256(v.read_bytes()).hexdigest() for k,v in
                 zip(["native","bindings","wasm"],[exe,bindings,wasm])},
        "native":native,"browser":browser}
validate(cases,report)
output.write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")

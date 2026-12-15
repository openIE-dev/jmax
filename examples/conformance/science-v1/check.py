"""Verify the pinned inventory and native numerical evidence. Uses no third-party modules."""
import math,sys,json,csv,io
from pathlib import Path

here=Path(__file__).resolve().parent

def match(x,y,tol):
    if type(x)==list:
        return type(y)==list and len(x)==len(y) and all(match(a,b,tol) for a,b in zip(x,y))
    return type(y) in (int,float) and math.isfinite(y) and abs(x-y)<=tol

def references():
    lines=(here/"reference.txt").read_text().splitlines()
    if len(lines)!=18 or lines[::6]!=["11.1.0","R version 4.5.2 (2025-10-31)","1.11.9"]:
        raise ValueError("reference version")
    return [list(map(float,lines[n+1:n+6])) for n in range(0,18,6)]

def validate(cases,report):
    if len(cases)!=115:
        raise ValueError("changed inventory")
    for mode in ("native","browser"):
        data=report[mode]
        if data.keys()!=cases.keys()|{"receiver"}:
            raise ValueError(mode+" coverage")
        for name,case in cases.items():
            if not match(case["expected"],data[name],case.get("atol",1e-12)):
                raise ValueError((mode,name,case,data[name]))
        for expected in references():
            if not match(expected,data["receiver"],1e-12):
                raise ValueError((mode,"receiver",expected,data["receiver"]))
        print(mode,"115 inputs matched and receiver matched all three references",data["receiver"])

if __name__=="__main__":
    root=here.parents[2]/"conformance/evidence/inventory-v1"
    cases=json.loads((root/"controls.json").read_bytes())
    common=here.parent/"common-v1"
    sys.path.insert(0,str(common))
    from run import scopes
    # Import the historical verifier by path so it cannot resolve to this file.
    from importlib.util import spec_from_file_location,module_from_spec
    spec=spec_from_file_location("common_check",common/"check.py")
    old=module_from_spec(spec)
    spec.loader.exec_module(old)
    raw=json.loads((common/"raw.json").read_bytes())
    for file,value in old.compare(root,raw).items():
        if (common/file).read_bytes()!=value.encode():
            raise ValueError(file)
    refs=[old.parse(raw[lang],lang,cases) for lang in scopes]
    reports=[]
    for platform in ("linux-x86_64","macos-arm64"):
        report=json.loads((here/(platform+".json")).read_bytes())
        validate(cases,report)
        for mode in ["native","browser"]:
            for key,case in cases.items():
                for ref in refs:
                    if not match(ref[key],report[mode][key],case.get("atol",1e-12)):
                        raise ValueError((mode,key))
        reports.append(report)
    if reports[0]["browser"]!=reports[1]["browser"] or any(reports[0]["sha256"][k]!=reports[1]["sha256"][k] for k in ("bindings","wasm")):
        raise ValueError("web engines differ")
    buf=io.StringIO()
    out=csv.writer(buf,lineterminator="\n")
    rows=list(csv.reader(io.StringIO((common/"comparison.csv").read_text())))
    out.writerow(rows[0]+["Linux x86-64","Apple silicon","WebAssembly"])
    for row in rows[1:]:
        out.writerow(row+[json.dumps(d[row[0]]) for d in [reports[0]["native"],reports[1]["native"],reports[0]["browser"]]])
    if "--generate" in sys.argv:
        (here/"comparison.csv").write_bytes(buf.getvalue().encode())
    if (here/"comparison.csv").read_bytes()!=buf.getvalue().encode():
        raise ValueError("comparison mismatch")

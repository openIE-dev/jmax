"""Offline black-box replay with disposable input, output and synthetic markers."""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib,json,subprocess,sys
exe=Path(sys.argv[1]).resolve()
def require(ok,label):
    if not ok:
        raise ValueError(label)
def call(name,**args):
    return {"id":1,"method":"tools/call","params":{"name":name,"arguments":args}}
def session(flags,requests):
    result=subprocess.run([exe,"mcp",*flags],cwd=base,input="".join(json.dumps(r)+"\n" for r in requests),
                          text=True,capture_output=True,timeout=30)
    require(result.returncode==0 and not result.stderr and "CANARY" not in result.stdout,"private response")
    rows=list(map(json.loads,result.stdout.splitlines()))
    require(len(rows)==len(requests),"response count")
    return [row.get("result",row) for row in rows]
with TemporaryDirectory() as d:
    base=Path(d)
    (base/"study.jm").write_text("6*7")
    (base/"input.csv").write_text("1,2,3\n")
    (base/"sibling.csv").write_text("4,5,6\n")
    (base/"private.csv").write_text("api_key=CANARY")
    stats=call("stats",file="input.csv")
    export=call("export",file="study.jm",format="json",output="result.json")
    control=call("eval",expr="6*7")
    blocked=[stats,export,call("plot",inputs=["input.csv"]),call("eval",expr="password=CANARY"),
             call("eval",expr="Bearer CANARY"),call("eval",expr="6*7",measure_energy=True)]
    rows=session([],blocked+[control])
    require(all(r["isError"] for r in rows[:-1]) and not rows[-1]["isError"] and
            "42" in str(rows[-1]) and not (base/"result.json").exists(),"default policy")
    flags=["--read","input.csv","--read","study.jm","--save","result.json","--allow-tool","export","--allow-tool","stats"]
    requests=[{"id":1,"method":"tools/list"},stats,export,export,control,call("stats",file="sibling.csv"),
              call("stats",file=str(base/"input.csv")),call("stats",file="../input.csv"),stats]
    rows=session(flags,requests)
    tools=sorted(x["name"] for x in rows[0]["tools"])
    require(tools==["export","stats"] and [x["isError"] for x in rows[1:]]==[False,False,True,True,True,True,True,False],"grant checks")
    json.loads((base/"result.json").read_text())
    for flag,path in [("--read","private.csv"),("--save","result.json"),("--read",".")]:
        p=subprocess.run([exe,"mcp",flag,path],cwd=base,input="",capture_output=True,text=True,timeout=10)
        require(p.returncode!=0 and "CANARY" not in p.stderr+p.stdout,"startup denial")
    print(json.dumps(dict(native=hashlib.sha256(exe.read_bytes()).hexdigest(),tools=tools,
        default_denied=len(blocked),scoped_denied=5,startup_denied=3,private_markers=3,
        recovery=True,export_json=True),sort_keys=True,indent=2))

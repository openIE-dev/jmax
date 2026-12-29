"""Collect the released command and MCP interfaces without invoking any tool."""
from pathlib import Path
import hashlib,json,re,subprocess,sys
exe=Path(sys.argv[1]).resolve()
def invoke(*args,stdin=""):
    return subprocess.check_output([exe,*args],input=stdin,text=True,timeout=10)
def store(name,table):
    Path(f"result/{name}.json").write_text(json.dumps(table,indent=2,ensure_ascii=False,sort_keys=True)+"\n")
assert invoke("--version").strip()=="jmax 0.1.34-rc.4"
commands={}
def visit(argv):
    helptext=invoke(*argv,"--help")
    if argv:
        commands[" ".join(argv)]={"usage":re.search("^Usage: (.+)$",helptext,re.M)[1],
            "summary":" ".join(helptext.split("Usage:")[0].strip().split()),
            "options":sorted(set(re.findall(r"(?<!\S)--[a-z][a-z0-9-]+",helptext)))}
    if "Commands:\n" in helptext:
        for sub in re.findall(r"^  ([a-z][a-z0-9-]+) +",helptext.split("Commands:\n")[1].split("\n\n")[0],re.M):
            if sub!="help":visit(argv+[sub])
visit([])
request=json.dumps(dict(jsonrpc="2.0",id=1,method="tools/list"))+"\n"
tools=json.loads(invoke("mcp",stdin=request))["result"]["tools"]
store("interfaces",dict(commands=commands,tools=tools,sha256=hashlib.sha256(exe.read_bytes()).hexdigest()))
print(len(commands),len(tools))

"""Exercise every published help path offline and test bounded one-shot execution."""
from offline import launch
from pathlib import Path
import hashlib, json, os, re, sys, tempfile

engine=Path(sys.argv[1]).resolve()
commands=[]
def checked(cmd, data=b""):
    code,out,err=launch(engine,[],cmd,data)
    if code:
        raise RuntimeError(cmd,code,err[:180])
    return out.decode()

def visit(args):
    body=checked([*args,"--help"])
    if "Usage:" not in body:
        raise ValueError(args)
    if args:
        commands.append(" ".join(args))
    if "Commands:\n" in body:
        listing=body.split("Commands:\n")[1].split("\n\n")[0]
        for name in re.findall(r"^  ([a-z][a-z0-9-]+) +",listing,re.M):
            if name!="help":
                visit([*args,name])

with tempfile.TemporaryDirectory() as work:
    os.chdir(work)
    visit([])
    if len(set(commands))!=99:
        raise ValueError("Review the changed CLI inventory")
    for cmd,data in [([],b"6*7\nexit\n"),(["session"],b"6*7\n"),(["eval","6*7"],b"")]:
        if "42" not in checked(cmd,data):
            raise ValueError(cmd)
    Path("private.csv").write_text("sessionId=FAKE_VALUE")
    Path("source.csv").write_text("2,3,5")
    os.link("source.csv","second.csv")
    for files,cmd,data in [(["private.csv"],["stats","private.csv"],b""),
                           (["second.csv"],["stats","second.csv"],b""),
                           ([],["eval","api_key=FAKE_VALUE"],b""),
                           ([],["session"],b"Bearer FAKE_VALUE\n"),
                           ([],["eval"]*1025,b"")]:
        try:
            launch(engine,files,cmd,data)
        except ValueError:
            continue
        raise ValueError("expected refusal")
    if checked(["eval","6*7"]).strip()!="I64(42)":
        raise ValueError("recovery")
    print(json.dumps(dict(binary=hashlib.sha256(engine.read_bytes()).hexdigest(),
        help=sorted(commands),reject=5,resumed=True),indent=2))

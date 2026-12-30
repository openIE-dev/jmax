"""Inventory fenced blocks without executing shell text from documents."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

root = Path(__file__).resolve().parents[3]
evidence = root / "conformance/evidence"
delivery = evidence / "release-rc11"
previous = evidence/"release-rc10"
manual = json.loads((evidence/"release-rc11/linux/manual.json").read_text())
keys = {re.sub(r"\.\d+$","",c["key"]) for c in manual["cases"] if c["state"]=="pass"}
browser = {line.split()[3] for line in (previous/"workflows.log").read_text().splitlines()
           if re.fullmatch(r"PASS \w+ \d+ [a-f0-9]{64}",line)}
guide = json.loads((evidence/"release-rc11/linux/notebook-rc5-cli_guide.txt").read_text())
cli = {case["command"] for case in guide["cases"] if case["exit"] == 0}
commands = {}
for case in json.loads((delivery/"linux/literal.json").read_text())["commands"]:
    if case["exit"] == 0:
        commands.setdefault(case["path"],set()).add(case["command"])
install = json.loads((delivery/"linux/install.json").read_text())["blocks"]
archive = json.loads((previous/"archive.json").read_text())["drivers"]
drivers = {r["driver"]:r["sha256"] for r in archive if r["exit"] == 0}
def shared(file,section):
    a,b=[json.loads((delivery/t/file).read_text())[section] for t in ("linux","mac")]
    if section=="cases":
        return {c["block"] for c in a if c["success"]} & {c["block"] for c in b if c["success"]}
    return set(a)&set(b)
cli_text=shared("cli-text.json","cases")
intro=shared("readme.json","blocks")
neural=json.loads((previous/"mac/neural-guide.json").read_text())
exports={(v["page"],v["block"]) for v in json.loads((previous/"exports.json").read_text())}
extended={(r["doc"],r["digest"]) for f in sorted((delivery/"historical").glob("*.json"))
          for r in json.loads(f.read_text())}
files = [root/"README.md", *root.glob("docs/src/**/*.md"), *root.glob("examples/**/*.md")]
out = csv.writer(sys.stdout,lineterminator="\n")
out.writerow(("document","block","line","format","sha256","evidence"))
for path in sorted(files):
    text = path.read_text()
    rel = path.relative_to(root).as_posix()
    forms = re.finditer(r"^ {0,3}(`{3,}|~{3,})([^\n]*)\n(.*?)^ {0,3}\1[ \t]*$",text,re.M|re.S)
    for n,m in enumerate(forms,1):
        body = m[3]
        digest = sha256(body.encode()).hexdigest()
        state = "review"
        lines = {line.strip() for line in body.splitlines() if line.strip()}
        driver=re.fullmatch(r'python3 (verify[\w]*\.py) "\$\(command -v jmax\)"',body.strip())
        if (rel,digest) in extended:
            state="pinned multi-step guide replayed"
        elif (rel,digest) in exports:
            state="pinned export and artifact replayed"
        elif rel=="README.md" and digest in intro:
            state="introductory workflow replayed"
        elif rel=="docs/src/reference/cli.md" and digest in cli_text:
            state="text example replayed with fixtures"
        elif rel=="docs/src/reference/cli.md" and digest==neural["block"]:
            state="CPU and Metal commands replayed on rc.10"
        elif rel=="docs/src/install.md" and digest in install:
            state="isolated install example"
        elif driver and (path.parent/driver[1]).is_file() and drivers.get(
                (path.parent/driver[1]).relative_to(root).as_posix())==sha256((path.parent/driver[1]).read_bytes()).hexdigest():
            state="archived driver with pinned runtime"
        elif lines and lines <= commands.get(rel,set()):
            state = "literal CPU commands"
        elif digest in browser and rel.startswith("docs/src/reference/"):
            state = "browser result checked on prior revision"
        elif rel in ("docs/src/hello.md","docs/src/tutorial/index.md") and m[2]=="jmax" and f"{rel}:{n+1}.1" in keys:
            state="source consumed by following manual command"
        elif f"{rel}:{n}" in keys:
            state = "manual cases recorded"
        elif rel=="docs/src/reference/cli.md" and m[2]=="sh":
            state="CPU commands recorded" if lines and lines<=cli else "review CLI prerequisites"
        elif m[2].strip().lower() in ("json","csv","toml"):
            state="data or request fixture"
        out.writerow((rel,n,1+text.count("\n",0,m.start()),m[2],digest,state))

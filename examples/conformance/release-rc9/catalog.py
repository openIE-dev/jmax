"""Inventory fenced blocks without executing shell text from documents."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

root = Path(__file__).resolve().parents[3]
evidence = root / "conformance/evidence"
delivery = evidence / "release-rc9"
manual = json.loads((evidence/"release-rc9/linux/manual.json").read_text())
keys = {c["key"].rsplit(".",1)[0] for c in manual["cases"] if c["state"]=="pass"}
browser = {line.split()[3] for line in (delivery/"workflows.log").read_text().splitlines()
           if re.fullmatch(r"PASS \w+ \d+ [a-f0-9]{64}",line)}
guide = json.loads((evidence/"release-rc9/linux/notebook-rc5-cli_guide.txt").read_text())
cli = {case["command"] for case in guide["cases"] if case["exit"] == 0}
commands = {}
for case in json.loads((delivery/"literal.json").read_text())["commands"]:
    if case["exit"] == 0:
        commands.setdefault(case["path"],set()).add(case["command"])
install = json.loads((delivery/"linux/install.json").read_text())["blocks"]
archive = json.loads((delivery/"archive.json").read_text())["drivers"]
drivers = {r["driver"]:r["sha256"] for r in archive if r["exit"] == 0}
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
        if rel=="docs/src/install.md" and digest in install:
            state="isolated install example"
        elif driver and (path.parent/driver[1]).is_file() and drivers.get(
                (path.parent/driver[1]).relative_to(root).as_posix())==sha256((path.parent/driver[1]).read_bytes()).hexdigest():
            state="archived driver with pinned runtime"
        elif lines and lines <= commands.get(rel,set()):
            state = "literal CPU commands"
        elif digest in browser and rel.startswith("docs/src/reference/"):
            state = "browser result checked"
        elif f"{rel}:{n}" in keys:
            state = "manual cases recorded"
        elif rel=="docs/src/reference/cli.md" and m[2]=="sh":
            state="CPU commands recorded" if lines and lines<=cli else "review CLI prerequisites"
        elif m[2].strip().lower() in ("json","csv","toml"):
            state="data or request fixture"
        out.writerow((rel,n,1+text.count("\n",0,m.start()),m[2],digest,state))

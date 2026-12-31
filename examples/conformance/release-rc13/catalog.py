"""Inventory fenced blocks without executing shell text from documents."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

root = Path(__file__).resolve().parents[3]
evidence = root / "conformance/evidence"
delivery = evidence / "release-rc13"
prior = evidence/"release-rc12"
previous = evidence/"release-rc10"
manual = json.loads((evidence/"release-rc13/linux/manual.json").read_text())
keys = {re.sub(r"\.\d+$","",c["key"]) for c in manual["cases"] if c["state"]=="pass"}
browser = {line.split()[3] for line in (previous/"workflows.log").read_text().splitlines()
           if re.fullmatch(r"PASS \w+ \d+ [a-f0-9]{64}",line)}
guide = json.loads((evidence/"release-rc13/linux/notebook-rc5-cli_guide.txt").read_text())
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
install.update(dict.fromkeys(shared("guide_install.json","blocks"),0))
intro=shared("readme.json","blocks")
neural=json.loads((previous/"mac/neural-guide.json").read_text())
exports={(v["page"],v["block"]) for v in json.loads((previous/"exports.json").read_text())}
extended={(r["doc"],r["digest"]) for f in sorted((prior/"historical").glob("*.json"))
          for r in json.loads(f.read_text())}
parity = {r["block"] for r in json.loads((delivery/"linux/parity.json").read_text())["results"].values()}
studies = (
    "64ea3b449ba93737deff6f359cede54285e99711314d1ac1bd1b7e0a5b75691c",
    "e6a10e38c5a1e89fec7cbdc6f410ea52cd44570f6bf5e622a1cc82a56776ec98",
    "db28adf48a7fbf175864f87b773452d3c502fbbf98b106466cc11bc90a2fcb40",
    "ef0767d5c693ddae23cdac5e124b5ca0353912d1c2ac6f53cde6b846c1843b67",
    "df2816121c33c58ff66555044e3257cda738a1eff6d721fa72e3a71237d140d7",
)
arrays = "PASS arrays" in (prior/"arrays-linux.log").read_text() and "PASS references" in (prior/"arrays-mac.log").read_text()
continuity = "PASS continuity" in (prior/"continuity.log").read_text()
statistics = {
    ('docs/src/reference/parity.md', 'ef08a1592fe8c36ccb60824daf4659ea41e0cdc81484d902e1e72e273a7e9b99'),
    ('examples/integrals/README.md', 'b0ce019a8be0101377bf334eadd32800bf2ec5c506ee90991e934b2a01cd05ae'),
    ('examples/statistics/README.md', '6ed4f22df9a57b9156e7de26b5d28d0707083d6fea9400de00ca95b6c7186aa8'),
    ('examples/statistics/README.md', '6e69bb43bae7a1ad5b48edd4b3e328d81d2efb73e9f122bf245a5b145a2ac60b'),
} if all("PASS statistics, historical performance gate and integral replay" in
         (prior/t/"stats.log").read_text() for t in ("mac","linux")) else set()
historic = {(r["doc"],r["block"]) for r in json.loads((delivery/"history.json").read_text()) if r["outputs"]}
def clean(platform):
    records = json.loads((delivery/platform/"guides.json").read_text())["results"]
    return {(r["doc"],r["block"]) for r in records if r["commands"] and all(not c["exit"] for c in r["commands"])}
reviewed = clean("linux") & clean("mac")
lessons = {(r["doc"],r["block"]) for r in json.loads((delivery/"linux/lessons.json").read_text())["results"]
           if r["outputs"] and "error" not in r}
batch = json.loads((delivery/"linux/batch.json").read_text())
resumed = json.loads((delivery/"linux2/resumed.json").read_text())
proof = json.loads((delivery/"linux/lean.json").read_text())
verified = {
    ('docs/src/reference/parity.md', '1bada4dd5f8c186aaf556e3d7dafaf7d861f90fd82232e4aa928cea05b749066'),
    ('docs/src/reference/parity.md', '1ee50b344d7cfd5d46260764ac74fdb018163f7aa092e0f72cf751e430c1696a'),
    ('examples/conformance/development/certified/README.md', 'ed4ce2091471634d0ba9fc168b8a40905c2abb50d9bc9255fea5037e3c195d97'),
    ('examples/conformance/development/parallel/README.md', '5d68eb84400718ac949e62174d11427940613fc20237ed2eadcfedc5cdfcfeaa'),
    ('examples/conformance/development/parallel/README.md', '7d2b8c3f58e2835233512b930485d914bbc753ddf12cf394f7c45eeee912e0e1'),
    ('examples/conformance/development/parallel/README.md', '462d255cafa854ebafe444adf618eea3ffc92e05549c1b939e16f78f71c53258'),
} if (batch["result"] == resumed["result"] and 31 <= resumed["reused"] < 128
      and proof["theorems"] == 22 and proof["missing_prover_rejected"]) else set()
def dispatch(platform):
    report = json.loads((delivery/platform/"extra.json").read_text())
    return report["blocks"] if all(a == b for a,b in report["pairs"]) else {}
clean_blocks = dispatch("linux")
if clean_blocks != dispatch("mac"):
    raise ValueError("Inconsistent dispatch evidence")
if (delivery/"linux/reference.log").read_text().count("PASS") == 3 and all(
        (delivery/t/"migration.json").is_file() for t in ("linux","mac")):
    clean_blocks.update({
        "examples/conformance/development/migration/README.md#1": "fc293b46fd76cf6d78c3b6717a145debd169afe8b25e3515fd7fd7d72c653ea9",
        "examples/conformance/development/range-sums/README.md#1": "8991123754c1becba34f6cc37068db74e4a6e6edeb40d6fe2e63bd033d41fbcc",
        "examples/conformance/development/seasonal/README.md#1": "73975f173bb70d95bd115e3fc276c90067a0b92fab9b2ae0bafbd0106fbb4c2c",
        "examples/stations/README.md#3": "7077f16972c82c5a0b37db260126e3649340bf262cb9659b0a1acbbbaaebe99b",
    })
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
        if clean_blocks.get(f"{rel}#{n}") == digest:
            state="native example or reference replay"
        elif (rel,digest) in verified:
            state="stable batch or proof workflow"
        elif (rel,digest) in lessons:
            state="tutorial or reference check on Linux"
        elif (rel,digest) in historic:
            state="pinned historical replay"
        elif (rel,digest) in reviewed:
            state="temporary directory replay on both platforms"
        elif rel=="docs/src/reference/parity.md" and digest in parity:
            state="direct and isolated numerical replay"
        elif rel=="examples/arrays/README.md" and arrays and digest in studies[:3]:
            state="pinned arrays and fresh reference comparison"
        elif rel=="examples/continuity/README.md" and continuity and digest in studies[3:]:
            state="synthetic continuity workflow"
        elif (rel,digest) in statistics:
            state="historical performance gate replay" if rel.startswith("docs/") else "native workflow replay"
        elif (rel,digest) in extended:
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

"""Generate the versioned engineering scorecard from reviewed release evidence."""
import csv
import hashlib
import io
import json
from pathlib import Path
import sys

BASE = Path(__file__).resolve().parent
REPO = "https://github.com/openIE-dev/jmax"
STAGES = ["Foundations", "Scientific workflows", "Extension and scale", "Customer studies", "Independent acceptance"]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def load(path):
    def unique(items):
        obj = dict(items)
        require(len(obj) == len(items), f"Duplicate key in {path}")
        return obj
    return json.loads(path.read_text(), object_pairs_hook=unique)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def score(base=BASE):
    plan, meta, results = [load(base / name) for name in ("scope-v1.json", "baseline.json", "results.json")]
    require(meta["scope"] == digest(base / "scope-v1.json"), "Scope changed. Publish a new version with an explicit migration.")
    require([t["id"] for t in plan] == list("ABCDEFGHIJKLMNOPQRSTUVWX"), "Missing track")
    evidence = {}
    for file, expected in meta["files"].items():
        path = base / "evidence" / meta["version"] / file
        require(digest(path) == expected, f"Changed evidence {file}")
        evidence[file] = path.read_text().splitlines()
    rows = []
    seen = set()
    for t in plan:
        code = t["id"]
        require(set(t["uses"]) <= seen, f"Invalid dependency {code}")
        seen.add(code)
        require(list(t["checks"]) == [code+f"{i:02}" for i in range(1,6)], "Missing criterion")
        for key, text in t["checks"].items():
            result = results.pop(key, {})
            status = result.get("state", "verified" if "evidence" in result else "open")
            require(status in ("open", "verified", "active", "blocked", "regressed"), f"Invalid status {key}")
            links = []
            if status == "verified":
                require(result["version"] == meta["version"], f"Stale result {key}")
                for file, anchors in result["evidence"].items():
                    require(file in evidence and anchors, f"No evidence for {key}")
                    positions = []
                    for line in anchors:
                        n = next((i for i, actual in enumerate(evidence[file], 1) if line and line in actual), None)
                        require(n is not None, f"{key} missing {line}")
                        positions.append(n)
                    links.append(f'{REPO}/blob/main/conformance/evidence/{meta["version"]}/{file}#L{min(positions)}')
                require(links, f"No evidence for {key}")
                require(key != "X05" or all(r["credit"] for r in rows), "Final acceptance requires all preceding checks")
            elif status in ("blocked", "regressed"):
                require(result.get("reason"), f"Missing reason {key}")
            rows.append(dict(id=key, phase=t["phase"], track=t["area"], reference=t["reference"],
                             state=status, credit=int(status=="verified"), criterion=text,
                             evidence=" ".join(links), note=result.get("reason","")))
    require(not results, "Unknown criteria in results")
    return plan, meta, rows


def tally(group):
    n = sum(r["credit"] for r in group)
    return n, len(group), f"{n/len(group):.1%}".replace(".0%", "%")


def render(base=BASE):
    plan, meta, rows = score(base)
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    n, count, percent = tally(rows)
    root = f"{REPO}/tree/main/conformance"
    out = [
        "# JMax completion tracker", "",
        f'**{percent} verified** · {n} of {count} criteria · {count-n} remaining · JMax {meta["version"]} · {meta["tested"]}', "",
        "[Blueprint](./blueprint.md) · [Download CSV](./completion.csv) · "
        f"[Scope and evidence]({root}) · [Reproduce numerical comparisons]({REPO}/tree/main/examples/conformance)", "",
        "Each row below counts five equally weighted outcomes. Select a workstream to see its tests and evidence. "
        "Open means that acceptance has yet to be demonstrated. Existing code can still have open criteria. "
        "A library check earns credit only for the library behavior it names.", "",
        "## Delivery phases", "", "| Phase | Verified | Progress |", "|---|---:|---:|"
    ]
    for i, name in enumerate(STAGES,1):
        a,b,p = tally([r for r in rows if r["phase"] == i])
        out.append(f"| {i} · {name} | {a}/{b} | {p} |")
    out += ["", "## Workstreams", "", "| Area | Reference | Verified | Progress |", "|---|---|---:|---:|"]
    sections = []
    for t in plan:
        code = t["id"]
        group = [r for r in rows if r["id"][0]==code]
        a,b,p = tally(group)
        out.append(f'| [{code} · {t["area"]}](#track-{code.lower()}) | {t["reference"]} | {a}/{b} | {p} |')
        deps = ", ".join(f"[{x}](#track-{x.lower()})" for x in t["uses"]) or "None"
        sections += ["", f'<a id="track-{code.lower()}"></a>', "", f'### {code} · {t["area"]} — {p}', "",
                     f'Phase {t["phase"]} · Inputs from {deps} · [All workstreams](#workstreams)', ""]
        for r in group:
            proofs = " ".join(f"[{url.split('/')[-1].split('.')[0]}]({url})" for url in r["evidence"].split())
            state = r["state"].capitalize()
            sections.append(f'- **{r["id"]} · {state}** — {r["criterion"]} {r["note"]} {proofs}'.rstrip())
    out += ["", "## Acceptance criteria", ""] + sections
    return {"completion.md":"\n".join(out)+"\n", "completion.csv":buf.getvalue()}


if __name__ == "__main__":
    for name, content in render().items():
        target = BASE.parent / "docs" / "src" / "reference" / name
        if "--check" in sys.argv:
            require(target.read_text()==content, f"Stale output {name}")
        else:
            target.write_text(content)
    print(render()["completion.md"].splitlines()[2])

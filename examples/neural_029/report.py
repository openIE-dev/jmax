"""Create a standalone HTML calibration report from a JMax network result."""
from html import escape
import json
from math import isfinite
from pathlib import Path
import sys


def number(x):
    if type(x) not in (int, float) or not isfinite(x):
        raise ValueError("expected a finite number")
    return x


def frame(title, upper, lower, left, right, paths):
    ticks = "".join(f'<path stroke="#dce4ec" d="M59 {y}H424"/>' for y in (20,70,120,170,220))
    return f"""<figure><figcaption>{title}</figcaption>
    <svg viewBox="0 0 452 262" role="img" aria-label="{title}">
    {ticks}<text x="49" y="25" text-anchor="end">{upper}</text>
    <text x="49" y="225" text-anchor="end">{lower}</text>
    <text x="59" y="247">{left}</text><text x="424" y="247" text-anchor="end">{right}</text>
    {paths}</svg></figure>"""


def render(doc):
    if doc["schema"] != "jmax.network.report.v1":
        raise ValueError("expected jmax.network.report.v1")
    loss = list(map(number,doc["loss"]))
    steps = len(loss)-1
    top = max(loss) or 1
    trace = " ".join(f"{59+365*i/steps:.3f},{220-200*x/top:.3f}" for i,x in enumerate(loss))
    curve = frame("Training loss",f"{top:.3f}",0,"Start",f"Update {steps}",
                  f'<polyline fill="none" stroke="#006b77" stroke-width="3" points="{trace}"/>')
    raw, calibrated = doc["raw"], doc["calibrated"]
    points = '<path d="M59 220 L424 20" stroke="#45556d" stroke-dasharray="4 5"/>'
    rows = ""
    for prefix, data in (("Raw",raw),("Calibrated",calibrated)):
        for i, (count,total,observed) in enumerate(data["reliability"]):
            n, s, y = map(number,(count,total,observed))
            if not n:
                continue
            if not 0<=s<=n or not 0<=y<=n:
                raise ValueError("invalid bin")
            x, h = 59+365*s/n, 220-200*y/n
            label = f"{prefix}, bin {i+1}, {n} samples, predicted {s/n:.1%}, observed {y/n:.1%}"
            if prefix == "Raw":
                points += f'<rect x="{x-6:.2f}" y="{h-6:.2f}" width="12" height="12" fill="none" stroke="#ac5600" stroke-width="2"><title>{label}</title></rect>'
            else:
                points += f'<circle cx="{x:.2f}" cy="{h:.2f}" r="4" fill="#006b77"><title>{label}</title></circle>'
            rows += f'<tr><th>{prefix} {i+1}</th><td>{n}</td><td>{s/n:.1%}</td><td>{y/n:.1%}</td></tr>'
    reliability = frame("Observed vs. predicted success", "100%", "0%", "0%", "100% predicted", points)
    scores = ""
    for name,key in (("Log loss","nll"),("Brier score","brier"),("Calibration error","ece"),("Accuracy","accuracy")):
        a,b = number(raw[key]),number(calibrated[key])
        scores += f'<tr><th>{name}</th><td>{a:.5f}</td><td>{b:.5f}</td></tr>'
    api = escape(str(doc["execution"]["api"]))
    device = escape(str(doc["execution"]["adapter"]))
    t = number(doc["temperature"])
    diff = calibrated["nll"]-raw["nll"]
    change = "was unchanged" if not diff else ("fell" if diff<0 else "rose")+f" by {abs(diff):.5f}"
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>JMax | Classification report</title>
<style>
*{{box-sizing:border-box}}body{{margin:auto;padding:clamp(16px,4vw,52px);max-width:1140px;color:#18334b;font:16px/1.5 system-ui,sans-serif}}
header{{border-top:5px solid #006b77;padding:15px 0 8px;color:#006b77;font-weight:700;overflow-wrap:anywhere}}
h1{{margin:0;font-size:clamp(26px,4vw,40px);line-height:1.16;letter-spacing:-.035em}}
p{{max-width:74ch}}h2,figcaption,summary{{font-size:1.1em;font-weight:650}}
main{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,370px),1fr));gap:20px}}
figure{{margin:16px 0 0}}svg{{width:100%;font:16px system-ui;fill:#3b5266}}
table{{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums;font-size:clamp(13px,2vw,16px)}}
th,td{{text-align:right;padding:.65em .2em;border-bottom:1px solid #dae1e9}}
th:first-child{{text-align:left}}thead{{background:#edf4f7}}summary{{cursor:pointer}}details{{margin-top:26px}}
b{{color:#006b77}}strong{{color:#994c00}}
</style><header>JMax / Neural classification · {api} · {device}</header>
<h1>Held-out log loss {change}</h1>
<p>Validation selected a temperature of <b>{t:g}</b>. Scores below use {len(raw["probabilities"])} held-out examples.
Lower values are better for the first three scores. Accuracy uses a 50% threshold.</p>
<table><thead><tr><th>Test metric</th><th>Raw</th><th>Calibrated</th></tr></thead><tbody>{scores}</tbody></table>
<main>{curve}{reliability}</main>
<p>Training loss moved from {loss[0]:.5f} to {loss[-1]:.5f} over {steps} updates.
Each <strong>orange square</strong> represents a raw prediction bin. Each <b>teal dot</b> represents a calibrated bin.
Below the dashed line, predicted success exceeds observed success.</p>
<details><summary>Inspect nonempty bins</summary>
<table><thead><tr><th>Bin</th><th>Count</th><th>Predicted</th><th>Observed</th></tr></thead><tbody>{rows}</tbody></table>
</details></html>
"""


if __name__ == "__main__":
    result = render(json.loads(Path(sys.argv[1]).read_text()))
    with Path(sys.argv[2]).open("x",encoding="utf-8") as output:
        output.write(result)

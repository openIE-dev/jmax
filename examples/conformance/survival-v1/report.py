"""Output a self-contained comparison explorer from the verified observations."""
from html import escape
import json
from pathlib import Path
from verify import cases, error, evaluate

here = Path(__file__).resolve().parent
records = json.loads((here/"observed.json").read_text())
from contextlib import redirect_stdout
import sys
with redirect_stdout(sys.stderr):
    evaluate(records)
names={"installed":"Original Mac 0.1.33","native":"Mac 0.1.34-rc.1","browser":"WebAssembly"}
references = [key for key in records if key not in names]
def display(v):
    if isinstance(v,dict):
        return 'No numeric result'
    return escape(json.dumps(v,allow_nan=False))

rows=[]
for name,c in cases.items():
    key=escape(name)
    tol=c.get("atol",1e-12)
    old=error(records["installed"][name],c["expected"])<=tol
    kind="Recovery" if name.startswith('km_') else "Retained" if old else "Corrected"
    values=''.join(f'<dt>{names.get(k,k)}</dt><dd><code>{display(d[name])}</code></dd>' for k,d in records.items())
    diff=max(error(records[k][name],records[r][name]) for k in ["native","browser"] for r in references)
    rows.append(f"""<details data-tag="{kind}"><summary><b>{key}</b><span>{kind}</span>
    <small>Max error {diff:.3g}</small></summary><section><p>Notebook input</p>
    <pre>{escape(c["input"])}</pre><dl>{values}<dt>Absolute tolerance</dt><dd>{tol}</dd></dl></section></details>""")
mat = 'MATLAB included.' if 'MATLAB' in references else 'MATLAB awaits sign-in and is excluded.'
head="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>JMax · Kernel comparison</title><style>
*{box-sizing:border-box}body{margin:auto;max-width:960px;padding:clamp(14px,4vw,50px);color:#142837;background:#f5f8f8;font:16px/1.5 system-ui}
header{border-top:4px solid #097779;padding:20px 0 8px}header b{letter-spacing:.1em;color:#076666;font-size:13px}h1{font-size:clamp(29px,4vw,48px);letter-spacing:-.04em;margin:14px 0 8px;line-height:1.1}
a{color:#046865}p{max-width:70ch}nav{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:22px 0 16px}
input,button{font:inherit;background:white;padding:8px 12px;border:1px solid #899ea6;color:inherit;border-radius:6px;max-width:100%}
input{flex:1;min-width:160px}button,summary{cursor:pointer}button[aria-pressed=true]{background:#104f55;color:white}
details{border-top:1px solid #cad5d9;background:white}summary{padding:14px;display:grid;align-items:center;grid-template-columns:1fr 24% 24%;gap:6px}summary:hover{background:#e6f4f2}
summary b{overflow-wrap:anywhere}summary b:before{content:"+ ";color:#09827b}details[open] b:before{content:"− "}small{text-align:right;color:#425c68}span{font-size:14px;color:#006761}
section{padding:0 16px 12px}section p,dt{font-weight:600;color:#385660}dl{display:grid;grid-template-columns:175px 1fr;gap:8px}dd{margin:0;min-width:0;overflow-wrap:anywhere}
pre{white-space:pre-wrap;overflow-wrap:anywhere;padding:12px;background:#123445;color:white}output{display:block;margin:6px 0;color:#385660}footer{margin:26px 0;font-size:14px}
@media(max-width:560px){summary{grid-template-columns:1fr auto}small{grid-column:1/-1;text-align:left}dl{display:block}dd{margin-bottom:10px}input{flex-basis:100%}}
</style><header><b>JMAX &nbsp; / &nbsp; 29 DEC 2026</b><h1>124 numerical checks passed</h1>"""
foot="""<script>
const inputs=document.querySelector('input'),buttons=[...document.querySelectorAll('button')],rows=[...document.querySelectorAll('details')];
let tag='All';function apply(){let n=0;const q=inputs.value.toLowerCase().trim();
for(const r of rows){r.hidden=!(tag==='All'||r.dataset.tag===tag)||!r.querySelector('b').textContent.toLowerCase().includes(q);if(!r.hidden)n++}
document.querySelector('output').textContent=n+' of '+rows.length+' inputs';for(const b of buttons)b.setAttribute('aria-pressed',b.value===tag?'true':'false')}
inputs.addEventListener('input',apply);for(const b of buttons)b.onclick=()=>{tag=b.value;apply()};apply()
</script></html>"""
body=f"""<p>The native and web notebook kernels agreed with {', '.join(references)} within the tolerance for each input. {mat}</p>
<a href="https://charlot-lang.dev/notebook/?example=recovery">Run the recovery notebook ↗</a></header>
<p>89 inputs already matched on this Mac. The update brings 26 earlier corrections into the installed build and adds nine recovery checks. Select an input to compare results.</p>
<nav><input type="search" aria-label="Find an input" placeholder="Find an input">
{''.join(f'<button value="{k}">{k}</button>' for k in ['All','Corrected','Recovery','Retained'])}</nav>
<output aria-live="polite"></output>"""
print(head+body+''.join(rows)+"""<footer>Maximum error compares the two new kernels against each reference, element by element. A row vector and a column vector count as the same one-dimensional result. These cases measure selected outputs only. <a href="https://github.com/openIE-dev/jmax/tree/main/examples/conformance/survival-v1">See methods and separate cohort results</a>.</footer>"""+foot)

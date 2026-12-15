"""Build an offline viewer only after validating the numerical comparisons."""
from pathlib import Path
import json
import sys
from verify_precision import controls, validate


def render(data):
    if data["errors"]!=validate(data):
        raise ValueError("precision error summary changed")
    payload=json.dumps([data,controls()],sort_keys=True,separators=(",",":")).replace("<","\\u003c")
    return PAGE.replace("/*DATA*/",payload)


PAGE="""<!doctype html>
<html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>JMax | Precision study</title>
<style>
*{box-sizing:border-box}body{background:#f6f8fa;color:#132d48;margin:auto;padding:clamp(16px,4vw,54px);max-width:1150px;font:16px/1.5 system-ui,sans-serif}
header{color:#006859;font-weight:650;display:flex;justify-content:space-between;border-bottom:1px solid #c7d4e1;padding-bottom:12px}
h1{font-size:clamp(32px,4vw,48px);margin:30px 0 0;letter-spacing:-.04em;line-height:1.15}
p{max-width:75ch}nav,main{display:grid;gap:20px;grid-template-columns:minmax(0,1fr) minmax(0,1fr)}
label,h2,summary{font-weight:650;font-size:16px}select{display:block;margin-top:6px;padding:10px;width:100%;border-radius:5px;background:white;color:inherit;border:1px solid #91a6bd;font:inherit}
code,pre{font:15px/1.6 ui-monospace,monospace;overflow-wrap:anywhere;white-space:pre-wrap}
#cmd{background:#122e4a;padding:17px;color:#e5f7fb;border-left:4px solid #00b49f;margin:20px 0}
main>section{background:white;min-width:0;padding:8px 18px;border:1px solid #d8dfe8;border-radius:6px}
h2{color:#006859;margin-bottom:4px}#notes{color:#475d72;font-size:15px}
svg{width:min(100%,310px);display:block;margin:auto}svg[hidden]{display:none}details{border-top:1px solid #c7d4e1;padding:15px 0}summary{cursor:pointer}
@media(max-width:670px){nav,main{grid-template-columns:minmax(0,1fr);gap:12px}pre{font-size:14px}}
</style>
<header><span>JMax / Computer algebra</span><span>0.1.30</span></header>
<h1>Precision study</h1>
<p>Compare 27 recorded calculations with independent results. Select a case and precision, then run the displayed command to reproduce it.</p>
<nav><label>Calculation<select id="case"></select></label>
<label>Significant digits<select id="digits"><option>40</option><option selected>80</option></select></label></nav>
<pre id="cmd"></pre>
<main aria-live="polite"><section><h2>JMax result</h2>
<svg id="plane" hidden viewBox="0 0 300 300" role="img" aria-label="Complex roots on the real and imaginary axes"></svg>
<pre id="value"></pre></section>
<section><h2>Independent reference</h2><pre id="reference"></pre></section></main>
<p id="notes"></p>
<details><summary>Inspect the numerical record</summary><pre id="record"></pre></details>
<p>References use SymPy 1.14 and mpmath 1.3. The diagram uses screen precision. The numbers retain the requested digits. Open the numerical record to inspect the exact root disk centers and scale.</p>
<script>
const [data,cases]=/*DATA*/;
const get=id=>document.getElementById(id), menu=get("case"), precision=get("digits");
for(const key of Object.keys(cases)){
 const label=key.replaceAll("-"," ");menu.add(new Option(label[0].toUpperCase()+label.slice(1),key));
}
menu.value="small-residual";
function plot(roots){
 const svg=get("plane");svg.replaceChildren();svg.hidden=!roots;
 svg.toggleAttribute("hidden",!roots);
 if(!roots)return;
 function shape(tag,attrs,label){
  const e=document.createElementNS("http://www.w3.org/2000/svg",tag);
  for(const [k,v] of Object.entries(attrs))e.setAttribute(k,v);
  if(label)e.textContent=label;svg.appendChild(e);
 }
 const m=Math.max(...roots.flatMap(z=>[Math.abs(Number(z.re)),Math.abs(Number(z.im))]))||1;
 shape("path",{d:"M15 150H285 M150 15V285",stroke:"#8197ae"});
 shape("text",{x:264,y:140,fill:"#475d72"},"Re");
 shape("text",{x:160,y:19,fill:"#475d72"},"Im");
 roots.forEach((z,i)=>{
  const x=150+108*Number(z.re)/m,y=150-108*Number(z.im)/m;
  shape("circle",{cx:x,cy:y,r:6,fill:"#007362"});
  shape("text",{x:x+9,y:y-5,fill:"#132d48"},String(i+1));
 });
}
const lines=a=>a.map((v,i)=>i+"   "+v).join("\\n");
function change(){
 const k=menu.value,d=precision.value,r=data.runs[d][k],ref=cases[k];
 get("cmd").textContent="jmax eval --digits "+d+" '"+r.input+"'";
 get("record").textContent=JSON.stringify(r,null,2);
 let v=r.decimal,w=ref.decimal,notes="";
 plot(r.roots);
 if(r.kind==="rational"||r.kind==="real"){
  if(r.exact) v=r.exact+"\\n\\n"+v;
  w=ref.reference+"\\n\\n"+w;
  notes=(r.working_places?"Interval endpoints agreed after rounding at "+r.working_places+" working decimal places. ":"The reduced fraction matches exactly. ")+"Relative error against the reference decimal is "+data.errors[d][k]+".";
 }else if(r.kind==="series"){
  v=lines(r.coefficients);w=lines(ref.coefficients);
  notes="All "+r.coefficients.length+" coefficients match exactly. The first column gives the power, starting at zero.";
 }else if(r.kind==="laplace"){
  v="Numerator\\n"+lines(r.numerator)+"\\n\\nDenominator\\n"+lines(r.denominator)+"\\n\\n"+r.domain;
  w=ref.transform+"\\n\\nRe(w) > "+ref.abscissa+"\\n\\n"+ref.samples.map(([s,y])=>"F("+s+") = "+y).join("\\n");
  notes="Coefficients are in ascending power order. The rational function, convergence boundary and all three sample values match.";
 }else{
  const display=([x,y,m],i)=>(i+1)+". Multiplicity "+m+"\\nRe  "+x+"\\nIm  "+y;
  v=r.roots.map(z=>[z.re,z.im,z.multiplicity]).map(display).join("\\n\\n");
  w=ref.roots.map(display).join("\\n\\n");
  notes="Pairs are matched by distance. Ordering may differ. The exact center of each isolating disk has radius "+r.isolation_radius+" around it. Each disk contains one distinct root.";
 }
 get("value").textContent=v;get("reference").textContent=w;get("notes").textContent=notes;
}
menu.onchange=precision.onchange=change;change();
</script></html>
"""

if __name__=="__main__":
    output=render(json.loads(Path(sys.argv[1]).read_text()))
    with Path(sys.argv[2]).open("x",encoding="utf-8") as file:
        file.write(output)

"""Standalone inspector for every canonical integral record."""
import json
from verify_integrals import controls, EXTRA, validate

PAGE = r"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pulse integrals · JMax</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:1020px;padding:26px 4% 60px;background:#081728;color:#eef4fe;font:16px/1.55 system-ui}
header,.bar{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}
header{border-bottom:1px solid #2c435d;padding-bottom:20px;letter-spacing:.1em}
h2,label,small{font:600 13px/1.5 ui-monospace,monospace;letter-spacing:.04em;color:#89e6ee;text-transform:uppercase}
h1{font-size:clamp(32px,5vw,52px);line-height:1.12;letter-spacing:-.04em;margin:26px 0 12px}
p{margin:6px 0 18px;color:#bed0e2;max-width:70ch}h2{margin:0 0 8px}
select,button,a{font:inherit;color:inherit;border-radius:6px;border:1px solid #567188;background:#152d44;padding:10px;min-width:0}
a,button{cursor:pointer;text-decoration:none}a:hover,button:hover{border-color:#81e1ec}
select{flex:1}section{border-radius:12px;padding:clamp(15px,3vw,26px);background:#102338;border:1px solid #29445e;margin:16px 0}
code,pre,#digest{font:14px/1.6 ui-monospace,monospace;overflow-wrap:anywhere;white-space:pre-wrap;color:#ffce86}
#answer{font-size:clamp(25px,3vw,36px);font-weight:600;line-height:1.28;overflow-wrap:anywhere}
#status{letter-spacing:.08em}#status.warn{color:#ffce86}
#plot{display:block;width:100%;max-height:260px}figure{margin:8px auto 12px}
figcaption{display:flex;justify-content:space-between;font:14px ui-monospace,monospace;color:#abbfd1}
details{border-top:1px solid #30475f;padding:10px 0}details:first-child{border:0}summary{cursor:pointer}
pre{color:#c6d7e6;margin:12px 0}#digest{color:#9badc2;font-size:12px}
#download{background:#86e7ef;color:#082136;font-weight:650}#ref{overflow-wrap:anywhere}
@media(max-width:580px){.bar{gap:6px}select{font-size:15px}button{padding-inline:12px}body{padding-top:16px}#download{text-align:center;width:100%}}
</style>
<header><strong>JMAX / 0.1.31</strong><small>Native integrals · 38 records</small></header>
<main><h1>When does a pulse converge?</h1>
<p>Inspect both tails of an exponential pulse. Switch between decay, steady amplitude and growth to see how the convergence test changes the answer.</p>
<label for="case">Recorded calculation</label>
<div class="bar"><select id="case"></select><button aria-label="Previous case" id="prev">←</button><button aria-label="Next case" id="next">→</button></div>
<section aria-live="polite"><div class="bar"><small id="status"></small><small id="params"></small></div>
<div id="answer"></div><figure id="figure"><svg id="plot" role="img" viewBox="0 0 720 184" aria-label="Pulse shape with the two tails shaded separately"></svg><figcaption><span id="lo"></span><span id="center"></span><span id="hi"></span></figcaption></figure>
<p id="ref"></p><code id="expr"></code></section>
<section><div class="bar"><h2 id="count">Derivation</h2><a id="download" download="integral.json">Save replay JSON</a></div>
<p>Expand any step to compare its input and output. Weight coefficients start at power zero.</p>
<div id="steps"></div></section>
<section><h2>Reproduce the calculation</h2><pre id="run"></pre>
<details><summary>Inspect exported record</summary><pre id="record"></pre></details></section>
<p>These records came from the Linux x86-64 CLI. SymPy supplied exact controls with the convergence sign checked by finite limits. The two numerical tails use mpmath. Native Mathematica replay is pending.</p><div id="digest"></div></main>
<script>
const [data,cases]=PAYLOAD;
const $=x=>document.getElementById(x),pick=$('case'),num=x=>x.split('/').map(Number).reduce((a,b)=>a/b);
const pretty=x=>JSON.stringify(x,null,2);
let url;
for(let [i,[key,expr,r]] of cases.entries()){
 let desc=r?'n = '+r.exponent+'   ·   a = '+r.coefficient+'   ·   b = '+r.center:key;
 pick.add(new Option(String(i+1).padStart(2,'0')+'   '+desc,key));
}
function plot(n,a,b){
 let radius=a<0?(n+6)/-a:a===0?2:3/a;
 let y=Array.from({length:361},(_,i)=>{let u=radius*Math.abs(i-180)/180;return u**n*Math.exp(a*u)});
 let peak=Math.max(...y),svg=$('plot');svg.replaceChildren();
 const add=(tag,attrs)=>{let el=document.createElementNS('http://www.w3.org/2000/svg',tag);for(let k in attrs)el.setAttribute(k,attrs[k]);svg.append(el)};
 for(let cy of [14,54,94,134,174])add('path',{d:'M0 '+cy+'H720',stroke:'#2e4860'});
 for(let [start,end,color] of [[0,180,'#62d8e8'],[180,360,'#ffc478']]){
  let d='';for(let j=start;j<=end;j++)d+=(j===start?'M':'L')+(2*j)+' '+(174-160*y[j]/peak);
  add('path',{d:d+'V174H'+(2*start)+'Z',fill:color,'fill-opacity':'.14'});
  add('path',{d,fill:'none',stroke:color,'stroke-width':3.5});
 }
 add('path',{d:'M360 4V180',stroke:'#d6dfec','stroke-dasharray':'5 6'});
 $('lo').textContent=(b-radius).toPrecision(4);$('hi').textContent=(b+radius).toPrecision(4);
 $('center').textContent='center '+b.toPrecision(4);
}
function show(){
 let [key,expr,r]=cases[pick.selectedIndex],v=data.results[key],c=v.condition;
 $('expr').textContent=expr;$('params').textContent=r?'Peak scaled to 1':'Additional check';
 $('status').textContent=v.status;$('status').className=v.status==='divergent'?'warn':'';
 $('figure').hidden=!r;
 if(r)plot(r.exponent,num(r.coefficient),num(r.center));
 let answer=v.exact||'No finite integral';
 if(v.status==='conditional')answer='Finite for '+c.variable+(c.relation==='gt'?' > ':' < ')+c.bound;
 $('answer').textContent=answer;
 let ref=v.exact?'Exact answer.':'Neither tail may be discarded.';
 if(v.status==='conditional'){
  let rate=v.rate[0]==='0'?v.parameter:v.rate[0]+' + ('+v.rate[1]+') '+v.parameter;
  ref=v.terms.map(t=>t.factor+' / (−('+rate+'))^'+t.negative_rate_power).join(' + ')+' on that interval. Divergent elsewhere.';
 }
 if(key==='odd')ref='The two signs cancel under symmetric truncation, but neither tail converges independently.';
 if(r)ref=r.status==='finite'?'Each half contributes '+r.left+'. Both halves were integrated independently.':'Both tails diverge. A finite plotting window cannot establish convergence.';
 $('ref').textContent=ref;
 $('count').textContent=v.steps.length+' derivation steps';
 $('steps').replaceChildren();
 for(let [i,s] of v.steps.entries()){
  let d=document.createElement('details'),h=document.createElement('summary'),p=document.createElement('pre');
  h.textContent=(i+1)+'   '+({substitute:'Substitute the '+s.input.side+' tail',tail_convergence:'Test each tail',exponential_limit:'Evaluate the base moment',integration_by_parts:'Integrate by parts at order '+s.output.order,sum_moments:'Sum weighted moments'})[s.rule];
  p.textContent=pretty(s);d.append(h,p);$('steps').append(d);
 }
 $('record').textContent=pretty(v);$('digest').textContent='CLI SHA-256  '+data.binary;
 $('run').textContent="jmax eval --digits 80 '"+expr+"'\njmax replay-integral integral.json --expect '"+expr+"'";
 if(url)URL.revokeObjectURL(url);
 url=URL.createObjectURL(new Blob([JSON.stringify(v)+'\n'],{type:'application/json'}));$('download').href=url;
}
function step(d){pick.selectedIndex=(pick.selectedIndex+d+cases.length)%cases.length;show()}
$('prev').onclick=()=>step(-1);$('next').onclick=()=>step(1);pick.onchange=show;pick.value='pulse-11';show();
</script></html>"""


def render(data):
    validate(data)
    cases = list(controls())+[(k,v,None) for k,v in EXTRA.items()]
    return PAGE.replace("PAYLOAD", json.dumps([data,cases],sort_keys=True).replace("<",r"\u003c"))

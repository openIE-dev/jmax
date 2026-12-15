"""Self-contained real-domain explorer from validated native evidence."""
import json
from verify_domains import controls, validate

PAGE = r"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Real algebra · JMax</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#071526;color:#ecf4fa;font:16px/1.55 system-ui}
main{max-width:1050px;margin:auto;padding:30px 5% 60px}
header,.top{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px}
header{border-bottom:1px solid #2b4156;padding-bottom:20px}header strong{letter-spacing:.14em}
small,label,h2{color:#82e5ed;font:600 13px/1.5 ui-monospace,monospace;letter-spacing:.055em}
h1{font-size:clamp(31px,5vw,52px);line-height:1.1;letter-spacing:-.04em;margin:30px 0 12px}
p{color:#b8cbdc;margin:6px 0 24px;max-width:66ch}
select,button{color:inherit;background:#112943;border:1px solid #4a657d;border-radius:6px;font:inherit;padding:10px;min-width:0}
select{flex:1}button{cursor:pointer;padding-inline:15px}button:hover{border-color:#67e3e6}
section{background:#0e2137;border:1px solid #28435d;border-radius:12px;padding:clamp(15px,3vw,28px);margin:15px 0}
h2{margin:0 0 8px;text-transform:uppercase}
code,pre{font-family:ui-monospace,monospace;overflow-wrap:anywhere;white-space:pre-wrap;font-size:14px}
code{color:#ffcf81}pre{color:#bdd2e3}
.row{padding:14px 0;border-top:1px solid #294158;overflow-wrap:anywhere}
.row b{font-size:18px}.set{color:#8fe5ed;float:right;max-width:100%}
.plot{clear:both;position:relative;margin:20px 8px 4px;height:43px;border-top:2px solid #496279}
.seg,.end,.tick{position:absolute;top:-3px;height:4px;background:#65dce8}
.end{width:12px;height:12px;top:-7px;border-radius:50%;border:2px solid #65dce8;transform:translateX(-50%)}
.tick{background:none;top:9px;font-size:14px;transform:translateX(-50%);color:#b8cbdc}
.closed{background:#65dce8}.open{background:#0e2137}
.note{color:#f9c271;font-size:14px;margin-top:9px}
summary{cursor:pointer;color:#b9d6e9;padding:10px 0}
@media(max-width:620px){.set{float:none;display:block}main{padding:18px 4%}.top{gap:6px}.row b{font-size:16px}select{font-size:15px}button{padding-inline:11px}}
</style>
<main><header><strong>JMAX / 0.1.30</strong><small>REAL ALGEBRA · 30 CASES</small></header>
<h1>Where does it hold?</h1>
<p>Inspect recorded native results alongside the independent SymPy study. Hollow circles exclude a point. Filled circles include it.</p>
<label for="case">STUDY</label><div class="top"><select id="case"></select><button id="prev" aria-label="Previous case">←</button><button id="next" aria-label="Next case">→</button></div>
<section><h2>Reproduce in the CLI</h2><code id="cmd"></code></section>
<section aria-live="polite"><h2 id="heading"></h2><div id="rows"></div><div class="note" id="note"></div></section>
<section><h2>Independent reference · SymPy 1.14.0</h2><div id="ref"></div>
<details><summary>Inspect the original records</summary><pre id="record"></pre></details></section>
<small>LINUX X86-64 · RECORDED OUTPUT</small><pre id="digest"></pre></main>
<script>
const [data,cases]=PAYLOAD;
const $=id=>document.getElementById(id),pick=$('case');
const node=(p,t,s,c)=>{let n=document.createElement(t);n.textContent=s;n.className=c||'';p.append(n);return n};
const sym=s=>s.replaceAll('**','^').replaceAll('-oo','−∞').replaceAll('oo','∞');
const interval=items=>items.map(([l,r,a,b])=>l===r?'{'+l+'}':(a?'[':'(')+sym(l)+', '+sym(r)+(b?']':')')).join(' ∪ ')||'∅';
const poly=(p,x)=>p.map((v,i)=>v==='0'?'':(i&&v==='1'?'':i&&v==='-1'?'-':v)+(i?x:'')+(i>1?'^'+i:'')).reverse().filter(Boolean).join(' + ').replaceAll('+ -','− ')||'0';
const ratio=(p,x)=>p.denominator.length===1?poly(p.numerator,x):'('+poly(p.numerator,x)+') / ('+poly(p.denominator,x)+')';
const num=x=>x==='-oo'?-Infinity:x==='oo'?Infinity:x.split('/').map(Number).reduce((a,b)=>a/b);
for(let [i,[key,cmd,ref]] of cases.entries()){
 let name=ref.expression?ref.expression+' · '+ref.assumption:key.replaceAll('-',' ');
 pick.add(new Option(String(i+1).padStart(2,'0')+'   '+name,key));
}
function show(){
 let [key,cmd,ref]=cases[pick.selectedIndex],v=data.results[key],rows=$('rows');
 $('cmd').textContent="jmax eval '"+cmd+"'";rows.replaceChildren();
 $('record').textContent=JSON.stringify({jmax:v,sympy:ref},null,2);
 $('digest').textContent=data.binary;
 let tracks=[];
 if(v.branches){
   $('heading').textContent='Solutions by parameter a';
   for(let b of v.branches){
     let text=b.kind==='unique'?'x = '+ratio(b.values[0],'a')+' ,  y = '+ratio(b.values[1],'a'):b.kind==='none'?'No solution':b.free.length===2?'Both variables free':b.dependent+' = '+ratio(b.offset,'a')+' + ('+ratio(b.slope,'a')+') '+b.free[0];
     tracks.push([text,b.when]);
   }
   $('ref').textContent='Unique on '+interval(ref.unique)+' with (x, y) = ('+ref.values.map(sym).join(', ')+'). '+ref.exceptions.map(e=>'At a = '+e.point+' the solution is '+e.solution+'.').join(' ');
   $('note').textContent='The determinant is '+poly(v.determinant,'a')+'. Singular values require a separate rank check.';
 }else{
   let arg=ratio(v.argument,'x'),f=({negate:'−('+arg+')',rational:arg,inverse_sqrt:'1 / √('+arg+')'})[v.operation]||v.operation+'('+arg+')';
   $('heading').textContent='Reduced expression   '+f;
   tracks.push(['Assumptions',v.assumption],['Defined for',v.domain]);
   if(v.solution) tracks.push(['Solution',v.solution]);
   $('ref').textContent=ref.solution?'Reduced to '+sym(ref.reduced)+'. Solution  '+interval(ref.solution):'Refined to '+ref.refined+'. Domain  '+interval(ref.domain);
   $('note').textContent=v.excluded.length?'Excluded by the original expression   '+interval(v.excluded):'The domain includes the stated assumptions.';
 }
 let marks=[...new Set(['-oo','oo',...tracks.flatMap(t=>t[1].flatMap(i=>i.slice(0,2)))])].sort((a,b)=>num(a)-num(b));
 const pos=x=>100*marks.indexOf(x)/(marks.length-1);
 for(let [title,items] of tracks){
   let row=node(rows,'div','','row');node(row,'span',interval(items),'set');node(row,'b',title);
   let plot=node(row,'div','','plot');plot.setAttribute('aria-hidden','true');
   for(let [l,r,a,b] of items){
     let seg=node(plot,'i','','seg');seg.style.left=pos(l)+'%';seg.style.width=pos(r)-pos(l)+'%';
     for(let [x,c] of [[l,a],[r,b]]) if(isFinite(num(x)))node(plot,'i','','end '+(c?'closed':'open')).style.left=pos(x)+'%';
   }
   for(let x of marks)node(plot,'span',sym(x),'tick').style.left=pos(x)+'%';
 }
 node(rows,'small','BOUNDARIES SHOWN IN ORDER · SPACING IS SCHEMATIC');
}
pick.onchange=show;
function step(d){pick.selectedIndex=(pick.selectedIndex+d+cases.length)%cases.length;show()}
$('prev').onclick=()=>step(-1);$('next').onclick=()=>step(1);pick.value='symmetric';show();
</script></html>"""


def render(data):
    validate(data)
    payload = json.dumps([data, list(controls())]).replace("<", r"\u003c")
    return PAGE.replace("PAYLOAD", payload)

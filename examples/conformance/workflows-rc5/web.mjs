// Run the literal published snippets with the deployed browser engine, not translated examples.
import {readFileSync as read} from 'node:fs';
import {createHash} from 'node:crypto';
const hash=x=>createHash('sha256').update(x).digest('hex');
const load=name=>import('data:text/javascript;base64,'+read(process.argv[2]+'/'+name).toString('base64'));
const {boundedModule,parseReport}=await load('budget-v1.js');
const api=await load('jmax_wasm.js');
const bytes=read(process.argv[2]+'/jmax_wasm_bg.wasm');
await api.default({module_or_path:boundedModule(new Uint8Array(bytes).buffer)});
console.log('Engine',hash(bytes));
for(const [name,ids] of Object.entries({builtins:[1,2],fields:[1],smith:[1,2],parity:[3,11]})){
 const source=read('docs/src/reference/'+name+'.md','utf8');
 const blocks=Array.from(source.matchAll(/^\x60{3}\w*\n([\s\S]*?)^\x60{3}$/gm),m=>m[1]);
 for(const id of ids){
  const code=blocks[id-1];
  const input=code;
  const answer=parseReport(api.workspace(input));
  function check(ok){if(!ok)throw Error(name+' block '+id+' failed')}
  const close=(x,y)=>Array.isArray(y)?Array.isArray(x)&&x.length===y.length&&y.every((v,i)=>close(x[i],v)):
    typeof x==='number'&&Number.isFinite(x)&&Math.abs(x-y)<=1e-11*Math.max(1,Math.abs(y));
  check(answer.ok);
  const values=answer.result?.numeric;
  if(name==='builtins')check(close(values,id===1?[5.375,3.5859375,0.5173583984375,0.6596354166666666,0.9804019968873764]:[2,3,4,-3]));
  if(name==='fields'){
    const [f,s]=answer.figures;
    check(answer.figures.length===2&&close(f.shape,[3,2,2])&&f.units.join(',')==='m,m,m,K'&&s.spec.title==='Upper slice');
    check(close(s.data[2],[[302,299],[306,303],[312,309]]));
  }
  if(name==='smith'&&id===2)check(close(values,[0.15,-0.2,-20/149,0.8]));
  if(name==='smith'&&id===1){
    const [g,hz,power,radius]=answer.figures[0].data;
    check(g.length===9&&hz[5]===915&&power[4]===0&&radius[0]===0.05);
    check(close(values,g));
  }
  if(name==='parity')check(close(values,id===3?[-4,13]:[1,2,3].map(i=>[1,2].map(j=>i*j*1e99/7))));
  console.log('PASS',name,id,hash(code));
 }
}

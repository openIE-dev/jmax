// Compile the supported sampled feedback graph to a dependency-free Rust controller.
// The JMax engine validates units, wiring, simulated behavior and project metadata.
import {initSync,diagram,model_project} from '../project/engine.mjs';
import {readFileSync,mkdirSync,writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {createHash} from 'node:crypto';
const sha=bytes=>createHash('sha256').update(bytes).digest('hex');
const read=name=>readFileSync(new URL(name,import.meta.url));
initSync({module:read('../project/jmax_wasm_bg.wasm')});
const template=read('controller.in.rs').toString();
function expect(ok,message){if(!ok)throw Error(message)}
const ns=value=>{
 const n=value*1e9;
 expect(Number.isSafeInteger(Math.round(n))&&Math.abs(Math.round(n)-n)<1e-5,'Use integer nanosecond clocks and times within safe integer range.');
 return Math.round(n);
};
const f=n=>{
 expect(Number.isFinite(n),'Expected a finite constant.');
 return n.toExponential(17);
};
export function compile(source){
 const text=source.trimStart();
 const graph=text.startsWith('{')&&JSON.parse(text).schema==='jmax.diagram.v1'
  ?diagram(text,false):model_project(text,'graph');
 const {blocks,wires,duration,steps}=JSON.parse(graph);
 const id=new Map(blocks.map(b=>[b.id,b]));
 const seen=new Set();
 function block(b,kind,unit){
  expect(b?.kind===kind&&b.unit===unit&&!seen.has(b.id),'Expected a distinct '+kind+' block in '+unit+'.');
  seen.add(b.id);return b
 }
 function input(b,port='a'){
  const w=wires.find(w=>w.to===b.id&&w.port===port);
  expect(w,'Missing '+b.id+'.'+port);
  return id.get(w.from)
 }
 const plant=block(blocks.find(b=>b.kind==='integrator'),'integrator','V');
 const control=block(input(plant),'hold','V/s');
 const gain=block(input(control),'gain','V/s');
 expect(gain.factor==='Hz','Expected gain in Hz.');
 const error=block(input(gain),'difference','V');
 expect(input(error,'b')===plant,'Expected negative plant feedback.');
 const ref=block(input(error),'hold','V');
 const step=block(input(ref),'step','V');
 const scopes=blocks.filter(b=>b.kind==='scope');
 expect(seen.size+scopes.length===blocks.length&&scopes.length===2,'Expected two scopes and no unrelated blocks.');
 const x=scopes.find(b=>input(b)===plant),u=scopes.find(b=>input(b)===control);
 expect(x?.unit==='V'&&u?.unit==='V/s','Expected voltage and action scopes.');
 const constants={SAMPLE:ns(ref.period),CONTROL:ns(control.period),GAIN:f(gain.value),
  A:ns(ref.at),B:ns(control.at),REF:f(ref.value),ACTION:f(control.value)};
 expect(constants.SAMPLE>0&&constants.CONTROL>0,'Invalid clock resolution.');
 const library=template.replace(/@([A-Z]+)@/g,(_,k)=>String(constants[k]));
 const stop=ns(duration);
 expect(stop%steps===0,'Choose an integral nanosecond output step.');
 const harness=[
  'const INITIAL: f64 = '+f(plant.value)+';',
  'const COMMAND: f64 = '+f(step.value)+';',
  'const STEP_NS: u64 = '+ns(step.at)+';',
  'const STOP_NS: u64 = '+stop+';',
  'const OUTPUT_NS: u64 = '+(stop/steps)+';'
 ].join('\n')+'\n';
 const run=JSON.parse(diagram(graph,true));
 const reference=['time_s,voltage_V,action_V_per_s',
  ...run.time.map((t,i)=>[t,run.scopes[x.id][i],run.scopes[u.id][i]].join(','))].join('\n')+'\n';
 const events=['time_s,block,event,before,after,voltage_V,action_V_per_s',
  ...run.events.map(e=>[e.time,e.block,e.kind,e.before,e.after,e.scopes[x.id],e.scopes[u.id]].join(','))].join('\n')+'\n';
 return {'controller.rs':library,'scenario.rs':harness,'graph.jmdg':graph,'scopes.csv':reference,'events.csv':events};
}
if(process.argv[1]&&import.meta.url===(await import('node:url')).pathToFileURL(process.argv[1]).href){
 try{
  const [source,directory]=process.argv.slice(2);
  expect(source&&directory,'Usage: node generate.mjs MODEL NEW_DIRECTORY');
  const outputs=compile(readFileSync(source,'utf8'));
  mkdirSync(directory);
  for(const [name,bytes] of Object.entries(outputs)){
   writeFileSync(join(directory,name),bytes,{flag:'wx'});
   console.log(sha(bytes),name);
  }
 }catch(error){console.error(String(error));process.exitCode=1}
}

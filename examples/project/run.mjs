// Run a JMax block-model script or project locally with Node 22+.
import {readFileSync} from 'node:fs';
import {initSync, model_project} from './engine.mjs';
const [file,format='scopes',...options]=process.argv.slice(2);
try{
 if(!file||!['scopes','events','graph','project','script'].includes(format))
  throw Error('Usage: node run.mjs FILE [scopes|events|graph|project|script] [--version NAME] [--set NAME]');
 initSync({module:readFileSync(new URL('./jmax_wasm_bg.wasm',import.meta.url))});
 let src=readFileSync(file,'utf8');
 const params=new Map();
 for(let i=0;i<options.length;i+=2){
  const option=options[i],value=options[i+1];
  if(!['--set','--version'].includes(option)||value===undefined||params.has(option))throw Error('Invalid option '+option);
  params.set(option,value);
 }
 if(params.size){
  const project=JSON.parse(model_project(src,'project'));
  if(params.has('--version')){
   const found=project.versions.find(v=>v.name===params.get('--version'));
   if(!found)throw Error('Unknown version.');
   project.current=found.state;
  }
  if(params.has('--set'))project.current.active=params.get('--set');
  src=JSON.stringify(project);
 }
 if(format==='scopes'||format==='events'){
  const {time,events,scopes}=JSON.parse(model_project(src,'run'));
  const ids=Object.keys(scopes);
  if(format==='events'){
   console.log(['time_s','block','event','before','after',...ids].join(','));
   for(const e of events)console.log([e.time,e.block,e.kind,e.before,e.after,...ids.map(id=>e.scopes[id])].join(','));
  }else{
   console.log(['time_s',...ids].join(','));
   time.forEach((t,i)=>console.log([t,...ids.map(id=>scopes[id][i])].join(',')));
  }
 }else process.stdout.write(model_project(src,format));
}catch(error){
 console.error(String(error));process.exitCode=1;
}

// Frozen planner adapter. Receives only the requests, with no reference values.
import {initSync,plan_study,workspace} from './kernel.mjs';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const binary=readFileSync('jmax_wasm_bg.wasm');
if(createHash('sha256').update(binary).digest('hex')!=='29e20bbecd91f6ef281df7acd3d65047b389770bab451bc1dcf53540c290ae50')throw Error('Wrong engine');
initSync({module:binary});
const rows=JSON.parse(readFileSync(0,'utf8'));
const responses=rows.map(request=>{
 let plan;
 try{plan=JSON.parse(plan_study(JSON.stringify(request)))}catch(e){return {declined:String(e)}}
 const r=JSON.parse(workspace(plan.source));
 return {plan,values:r.result?.numeric,error:r.error};
});
process.stdout.write(JSON.stringify(responses));

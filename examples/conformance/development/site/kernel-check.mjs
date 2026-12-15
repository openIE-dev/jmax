import {writeFileSync,readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import {initSync,site_study,session_workspace} from './kernel.mjs';

const wasm=readFileSync('jmax_wasm_bg.wasm');
initSync({module:wasm});
console.log('WASM',createHash('sha256').update(wasm).digest('hex'));
const s=JSON.parse(readFileSync('corridor.json'));
function run(edit=()=>{}){
 const x=structuredClone(s);
 edit(x);
 return JSON.parse(site_study(JSON.stringify(x)));
}
const result=run();
writeFileSync('result.json',JSON.stringify(result,null,2)+'\n');
assert.deepEqual(result.transport_min,[9855,170,55]);
for(const {name,covered,qualified,eligible,blocks} of result.gateways)console.log(name,covered,qualified,eligible,blocks);
assert.equal(run(x=>x.gateways[0].backup_kbps=160).gateways[0].qualified,6);
assert.equal(run(x=>x.outages=[]).gateways[0].qualified,6);
assert.equal(run(x=>x.radio.reserve_db=110).gateways[0].covered,0);
for(const edit of [x=>x.gateways[0].panel_w=0,x=>x.design.budget_usd=1,x=>x.gateways[0].permission=false,x=>x.gateways[0].mast_m=13,x=>x.gateways[0].battery_wh=0]){
 assert.equal(run(edit).gateways[0].eligible,0);
}
for(const i of [0,5,-1]){
 const g=run(x=>{const samples=x.gateways[0].profiles[0].terrain_m;samples[i<0?samples.length-1:i]=null}).gateways[0];
 assert.equal(g.eligible,0);assert.equal(g.links[0].link,null);assert.equal(g.links[0].service_pct,null);
}
for(const edit of [x=>x.radio.mhz=0,x=>x.targets.reverse(),x=>x.gateways[1].profiles[2].distance_m=100,x=>x.outages[0].end_min=10,x=>x.radio.foo=1,x=>x.gateways[0].profiles[1].terrain_m[0]+=1])assert.throws(()=>run(edit));
assert.deepEqual(run(),result);
console.log('PASS service and installation controls');
if(process.argv[2]){
 const source=readFileSync(process.argv[2],'utf8');
 const output=JSON.parse(session_workspace(709,source));
 assert(output.ok,output.error);
 const [distance,clearance]=output.figures[0].data;
 const g=s.gateways[1],p=g.profiles[3],z=p.terrain_m;
 assert.equal(distance.length,z.length);
 const a=z[0]+g.mast_m,b=z.at(-1)+s.targets[3].mast_m;
 for(let i=0;i<z.length;i++){
  const f=i/(z.length-1),d=f*p.distance_m;
  assert(Math.abs(distance[i]-d)<1e-8);
  assert(Math.abs(clearance[i]-(a*(1-f)+b*f-z[i]-d*(p.distance_m-d)*3/(8*6371000)))<1e-8);
 }
 console.log('PASS exported JMax script',z.length,'clearances');
}

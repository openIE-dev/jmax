import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import {initSync,_eval} from './kernel.mjs';
const module=readFileSync('jmax_wasm_bg.wasm');
console.log('WASM',createHash('sha256').update(module).digest('hex'));
initSync({module});
const {rows,vectors}=JSON.parse(readFileSync('smith.json','utf8'));
const rational=x=>x.split('/').map(Number).reduce((a,b)=>a/b);
let error=0;
function compare(op,x,y) {
  const result=JSON.parse(_eval(op+'('+JSON.stringify(x)+')'));
  assert.equal(result.ok,true,result.error);
  const a=result.numeric;
  assert.equal(a.length,y.length);
  for(let i=0;i<y.length;i++){
    const b=rational(y[i]);
    const delta=Math.abs(a[i]-b);
    assert(Number.isFinite(a[i])&&delta<=2e-14,op+' at '+i);
    error=Math.max(error,delta);
  }
}
for(const r of rows) {
  const gamma=r.gamma.map(rational);
  compare('smith_sphere',gamma,r.sphere);
  compare('stereographic',[...gamma,(r.mhz-850)/150,r.incident_mw/100],r.sphere4);
}
for(const v of vectors)compare('stereographic',v.input.map(rational),v.lifted);
console.log('PASS',rows.length,'Smith spheres,',rows.length,'frequency/power lifts and',vectors.length,'general lifts');
console.log('Maximum absolute forward error',error);
import {workspace,session_workspace} from './kernel.mjs';
const near=(a,b)=>assert.ok(Number.isFinite(a)&&Number.isFinite(b)&&Math.abs(a-b)<=2e-13*Math.max(1,Math.abs(b)),a+' differs from '+b);
const same=(a,b)=>{assert.equal(a.length,b.length);a.forEach((x,i)=>near(x,b[i]))};
for(const v of vectors){
  const expr='inverse_stereographic(stereographic('+JSON.stringify(v.input.map(rational))+'))';
  const result=JSON.parse(_eval(expr));
  assert.equal(result.ok,true,expr);same(result.numeric,v.input.map(rational));
}
const src=readFileSync('smith-power.jm','utf8');
const packet=JSON.parse(workspace(src));
assert.equal(packet.ok,true,packet.error);
for(let i=0;i<3;i++)assert.deepEqual(JSON.parse(session_workspace(91,src)).figures,packet.figures);
const f=packet.figures[0],s=f.study;
assert.deepEqual(f.units,['1','MHz','mW','1']);
rows.forEach((r,i)=>{
 const g=r.gamma.map(rational);
 same(f.data[0][i],g);near(f.data[1][i],r.mhz);near(f.data[2][i],r.incident_mw);near(f.data[3][i],rational(r.radius));
 same(f.sphere[i],r.sphere.map(rational));same(s.net_w[i].map(x=>x*1000),r.net_mw.map(rational));
 const [u,v,h,w]=s.recovered[i];same([u,v,(s.center_hz+s.span_hz*h)/1e6,s.scale_w*w*1000],[...g,r.mhz,r.incident_mw]);
});
for(const x of ['[0,0,-1]','[0,1,1]','[1]','[[1,0],[0,0]]','[1,0],1'])assert.equal(JSON.parse(_eval('inverse_stereographic('+x+')')).ok,false);
for(const x of ['[2],[1]','[2],[1],[-1]','[2],[-1],[0]','[2],[1],[0,1]','qty([1],"MHz"),qty([3],"V"),[0]','qty([1],"Hz"),qty([3],"W"),qty([1],"V")'])assert.equal(JSON.parse(workspace('plot smith [[0,0]], '+x)).ok,false);
console.log('PASS 28 inverses, 9 signed power intervals, 9 four-coordinate recoveries, 11 rejections, 3 warm sessions');

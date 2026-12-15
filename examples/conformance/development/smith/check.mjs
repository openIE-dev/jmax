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

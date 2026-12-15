import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {initSync,session_workspace} from './kernel.mjs';

const wasm=readFileSync('jmax_wasm_bg.wasm');
const hash=createHash('sha256').update(wasm).digest('hex');
console.log('WASM',hash);
initSync({module:wasm});
const script=readFileSync('temperature.jm','utf8');
const p=JSON.parse(session_workspace(991,script));
assert(p.ok,p.error);
const get=name=>p.variables.find(v=>v.name===name);
const fields=['temperature','dx','dy','dz'];
const axes=['x','y','z'].map(name=>get(name).numeric);
assert.deepEqual(axes,[[0,2,5],[0,3],[0,4]]);
for(const name of fields){
 const a=get(name).array;
 assert.deepEqual(a.shape,[3,2,2]);
 assert.equal(a.order,'column-major');
 assert.equal(a.values.length,12);
}
for(const [k,z] of axes[2].entries())for(const [j,y] of axes[1].entries())for(const [i,x] of axes[0].entries()){
 const r=i+3*(j+2*k);
 const t=290+2*x-y+3*z;
 assert.deepEqual(fields.map(name=>get(name).array.values[r]),[t,y,-x||0,z]);
 if(k===1)assert.equal(p.figures[0].data[0][i][j],t)
}
assert.equal(p.figures[0].spec.kind,'Surface');
console.log('Verified 12 temperatures, 36 vector components, 6 surface vertices');
const measured=script.replace(/let ([xyz]) = (\[.*\])/g,'let $1 = qty($2,"m")');
const u=JSON.parse(session_workspace(992,measured));
if(!u.ok){
 assert.match(u.error,/Unsupported unit function reshape/);
 console.log('Open unit check:',u.error)
}else{
 console.log('Unit expressions ran. Check display units and rendering separately.')
}

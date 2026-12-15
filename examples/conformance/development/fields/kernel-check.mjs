import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import {initSync,session_workspace} from './kernel.mjs';
const wasm=readFileSync('jmax_wasm_bg.wasm');
initSync({module:wasm});
console.log('WASM',createHash('sha256').update(wasm).digest('hex'));
const run=src=>JSON.parse(session_workspace(993,src));
function packet(src){
 const p=run(src);
 assert(p.ok,p.error);
 return p
}
const code=readFileSync('grid.jm','utf8'),grid=packet(code),f=grid.figures[0];
assert.deepEqual(f.shape,[3,2,2]);
assert.deepEqual(f.units,['m','m','m','K','m/s','m/s','m/s']);
assert.deepEqual(grid.figures[1].data[2],[[302,299],[306,303],[312,309]]);
assert.deepEqual(f.data.slice(0,3),[[0,2,5],[0,3],[0,4]]);
for(let i=0;i<12;i++){
 const x=[0,2,5][i%3],y=Math.floor(i/3)%2*3,z=Math.floor(i/6)*4;
 assert.deepEqual(f.data.slice(3).map(a=>a[i]),[290+2*x-y+3*z,y,-x||0,z])
}
const converted=packet(code.replace('[0,2,5],"m"','[0,200,500],"cm"').replace('[0,3],"m"','[0,300],"cm"'));
const cm=converted.figures[0];
assert.deepEqual(cm.units.slice(0,3),['cm','cm','cm']);
assert.deepEqual(cm.data.slice(0,3).map(a=>a.map(v=>v/100)),f.data.slice(0,3));
assert.deepEqual(cm.data.slice(3),f.data.slice(3));
assert.deepEqual(packet(code).figures,grid.figures);
console.log('PASS 12 temperatures, 36 vector components, six slice heights, metre and centimetre equivalence');
const plume=packet(readFileSync('thermal.jm','utf8')).figures[0];
assert.deepEqual(plume.shape,[25,17,13]);
let maxError=0;
for(let i=0;i<5525;i++){
 const x=i%25/4-3,y=Math.floor(i/25)%17/4-2,z=Math.floor(i/425)/4;
 const q=Math.exp(-((x-z*.35)**2+(y+.4)**2+(z-1.1)**2));
 const expected=[290+28*q,.4*q-.2*y,.2*x,1.3*q];
 expected.forEach((v,k)=>{maxError=Math.max(maxError,Math.abs(plume.data[k+3][i]-v))})
}
assert(maxError<2e-12);
console.log('PASS 5525 temperatures and 16575 components, max error',maxError);
for(const bad of [
 code.replace('0,2,5','0,2,2'),code.replace('0,2,5','0,5'),
 code.replace('0,3],"m"','0,3],"s"'),code.replace('m/s','V'),
 code.replace('[3,2,2]','[2,3,2]'),code.replace('[3,2,2]','qty([3,2,2],"m")'),
 code.replace('[:,:,1]','[:,:,qty(1,"K")]'),code.replace('dx,dy,dz','dx,dy')
]) assert.equal(run(bad).ok,false,bad);
console.log('PASS 8 invalid field definitions rejected');

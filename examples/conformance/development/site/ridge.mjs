import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import {initSync,session_workspace} from './kernel.mjs';

const wasm=readFileSync('jmax_wasm_bg.wasm');
initSync({module:wasm});
console.log('WASM',createHash('sha256').update(wasm).digest('hex'));
const source=readFileSync('ridge.jm','utf8');
for(const [a,b] of [[112,112],[112,120],[120,112],[112,112]]){
 const p=JSON.parse(session_workspace(417,source.replace('height_a = 112.0','height_a = '+a+'.0').replace('height_b = 112.0','height_b = '+b+'.0')));
 assert(p.ok,p.error);
 const [x,valley,ridge]=p.figures[0].data;
 assert.deepEqual(x,[0,100,200,250,300,400,500,600,700,800,900,1000]);
 const terrain=[100,99,98,97,96,95,94,95,96,97,98,100];
 for(const [i,d] of x.entries()){
  const line=((1000-d)*a+d*b)/1000;
  assert(Math.abs(valley[i]-(line-terrain[i]))<1e-10);
  assert(Math.abs(ridge[i]-(line-(d===250?115:terrain[i])))<1e-10)
 }
 const mid=x.indexOf(500),min=Math.min(...ridge);
 assert.equal(valley[mid],ridge[mid]);assert(ridge[mid]>0);
 assert.equal(x[ridge.indexOf(min)],250);
 console.log(JSON.stringify({a,b,midpoint:ridge[mid],valleyMin:Math.min(...valley),ridgeMin:min}))
}

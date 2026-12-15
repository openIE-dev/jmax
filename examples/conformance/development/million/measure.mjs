import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {initSync,session_workspace} from './kernel.mjs';
import assert from 'node:assert/strict';
const module=readFileSync('jmax_wasm_bg.wasm'),src=readFileSync('signal.jm','utf8');
initSync({module});
console.log('WASM',createHash('sha256').update(module).digest('hex'));
const start=performance.now();
const text=session_workspace(900,src);
const packet=JSON.parse(text);
assert.equal(packet.ok,true,packet.error);
const y=packet.figures[0].data[0];
assert.equal(y.length,1000000);
let err=0,min=0,max=0;
for(let i=0;i<y.length;i++){
 const want=Math.cos(i/16000)+3*Math.exp(-Math.abs(i-501237));
 err=Math.max(err,Math.abs(y[i]-want));
 if(y[i]>y[max])max=i;
 if(y[i]<y[min])min=i;
}
assert(err<2e-13);
assert.equal(max,501237);
console.log(JSON.stringify({samples:y.length,min,max,err,peak:y[max],bytes:text.length,ms:Math.round(performance.now()-start)}));

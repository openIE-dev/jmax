import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {initSync,_eval,session_workspace} from './kernel.mjs';
initSync({module:readFileSync('jmax_wasm_bg.wasm')});
const sample=readFileSync('amplifier.jm','utf8');
assert.deepEqual(JSON.parse(_eval(sample)).numeric,[2,2,9.5,6.5]);
const header=sample.slice(0,sample.indexOf('let west'));
const rows=readFileSync('julia.csv','utf8').trim().split('\n');
assert.equal(rows.length,297);
for(const [index,line] of rows.entries()){
 const [i,j,...expected]=line.split(',').map(Number);
 assert.equal(index,9*(i+16)+j+4);
 const g=(i/8).toFixed(3),h=(-i/8).toFixed(3),x=(j/2).toFixed(1);
 const src=header+'let west = calibrate('+g+',-0.5)\nlet east = calibrate('+h+',0.5)\nlet mut gain = '+g+'\nlet frozen = |x| gain*x\ngain += 9.0\n[west('+x+'),east('+x+'),frozen('+x+')]';
 const plain=JSON.parse(_eval(src)),ws=JSON.parse(session_workspace(723,src));
 assert.deepEqual(plain.numeric,expected,src+JSON.stringify(plain));
 assert.deepEqual(ws.result?.numeric,expected,src+JSON.stringify(ws));
}
console.log('PASS 297 Julia cases, 891 exact scalar comparisons in each of two JMax evaluation modes');

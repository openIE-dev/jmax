import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import {initSync,_eval,session_workspace} from './kernel.mjs';
const bytes=readFileSync('jmax_wasm_bg.wasm');
initSync({module:bytes});
console.log('WASM',createHash('sha256').update(bytes).digest('hex'));
const cases=[
 ['let mut gain = 2.0\nlet f = |x| x*gain\ngain = 5.0\nf(3.0)',6],
 ['let f = |x,y| x+y\nf(3.0,4.0)',7],
 ['fn amplifier(gain: f64):\n  return |x| gain*x\nlet a = amplifier(2.0)\nlet b = amplifier(3.0)\n[a(4.0),b(4.0)]',[8,12]],
 ['let gain = 3.0\nlet f = |gain| |x| gain*x\nf(5.0)(2.0)',10],
 ['let offset = 1.0\nlet dec = |x| x-offset\nlet f = |x| dec(dec(x))\nf(8.0)',6],
 ['let f = |x| x+1.0\n[f(x) for x in [1.0,2.0,3.0]]',[2,3,4]],
 ['fn fact(n: i64) -> i64:\n  if n <= 1:\n    return 1\n  else:\n    return n*fact(n-1)\nfact(5)',120]
];
for(const [s,v] of cases){
 const plain=JSON.parse(_eval(s));
 assert.deepEqual(plain.numeric,v,JSON.stringify(plain));
 for(let i=0;i<2;i++){
  const w=JSON.parse(session_workspace(157,s));
  assert.deepEqual(w.result?.numeric,v,JSON.stringify(w));
 }
}
for(const s of ['let f = |x| x\nf(1.0,2.0)','let f = |x,x| x\nf(1.0)','let f = |x| x+unbound\nf(1.0)','let f = |x| x\nf([1.0])']){
 assert.equal(JSON.parse(session_workspace(157,s)).ok,false);
 assert.equal(JSON.parse(session_workspace(157,cases[0][0])).result.numeric,6);
}
console.log('PASS closure snapshots, shadowing, factories, composition, comprehensions, recursion and recovery');

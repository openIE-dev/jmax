import {readFileSync} from "node:fs";
import assert from 'node:assert/strict';
import {initSync,_eval} from './kernel.mjs';
initSync({module:readFileSync('./jmax_wasm_bg.wasm')});
for(const [source,expected] of [
 ['let total = 0\nfor i in [1..=4]:\n  total += i\ntotal',10],
 ['let t = 0.0\nfor i in [1.0,2.0,3.0]:\n  t += i\nt',6],
 ['let n = 0\nwhile n < 4:\n  n += 1\nn',4],
 ['[x+2 for x in [1..=4]]',[3,4,5,6]],
 ['sum(i for i in 1..=1000000)',500000500000],
 ['[i for i in 1..=1000000 if i % 500000 == 0]',[500000,1000000]],
 ['let n = 0\nfor i in 1..=1000000:\n  n += i\nn',500000500000]
]){
 const answer=JSON.parse(_eval(source));
 assert.equal(answer.ok,true,JSON.stringify(answer));
 assert.deepEqual(answer.numeric,expected);
 console.log('PASS',JSON.stringify(expected));
}

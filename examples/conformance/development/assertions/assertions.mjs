import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import {initSync,_eval,session_workspace} from './kernel.mjs';
const bytes=readFileSync('jmax_wasm_bg.wasm');
initSync({module:bytes});
console.log('WASM',createHash('sha256').update(bytes).digest('hex'));
const ratio='fn ratio(x: f64) -> f64:\n  assert x > 0.0, "positive"\n  return x*2.0\n';
const expect=(code,expected)=>{
 for(const raw of [_eval(code),session_workspace(921,code),session_workspace(921,code)]){
  const result=JSON.parse(raw);
  if(typeof expected==='string'){
   assert.equal(result.ok,false,code+raw);
   assert(result.error.includes(expected),code+raw);
  }else{
   assert.equal(result.ok,true,code+raw);
   assert.equal(result.result?.numeric??result.numeric,expected);
  }
 }
}
for(const src of ['ratio(-2.0)','ratio(-2.0)\n42','let a = ratio(-2.0)\n42']){
 expect(ratio+src,'Assertion failed in ratio at 2:3 · positive');
 expect(ratio+'ratio(2.0)',4);
}
expect('assert false, "outside range"\n42','script at 1:1 · outside range');
expect('assert true\n42',42);
expect('assert 1\n42','expected a boolean');
expect('let n = 0\nfor i in 1..=3:\n  assert i < 3, "third"\n  n += i\nn','third');
expect('let n = 0\nwhile n < 3:\n  assert n < 3\n  n += 1\nn',3);
console.log('PASS assertions, discarded results, diagnostic locations, loops and recovery');

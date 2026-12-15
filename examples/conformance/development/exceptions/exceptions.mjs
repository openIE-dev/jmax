import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import {initSync,_eval,session_workspace} from './kernel.mjs';
const bytes=readFileSync('jmax_wasm_bg.wasm');
initSync({module:bytes});
console.log('WASM',createHash('sha256').update(bytes).digest('hex'));
const read=name=>readFileSync(name+'.jm','utf8');
const check=(source,expected)=>{
 for(const raw of [_eval(source),session_workspace(809,source),session_workspace(809,source)]){
  const result=JSON.parse(raw);
  if(expected instanceof RegExp){
   assert.equal(result.ok,false,raw);
   assert.match(result.error,expected);
  }else{
   assert.equal(result.ok,true,raw);
   assert.deepEqual(result.result?.numeric??result.numeric,expected);
  }
 }
};
check(read('diagnostics'),/Assertion failed in validate at 2:3 · nonpositive power\n  called from adjust at 6:10\n  called from script at 8:1/);
check(read('recover'),[0,2,4,10]);
check(read('recover').replace('adjust(-1.0)','adjust(2.0)'),[1,99,2.5,10]);
check(read('recover'),[0,2,4,10]);
check(read('lexical'),[10,6,4,42,7,120]);
check('try:\n  raise "limit"\ncatch reason:\n  raise reason',/limit\n  raised in script at 2:3\n  raised in script at 4:3/);
check('let invalid = 10 % 0\ntry:\n  invalid\ncatch err:\n  invalid',/division by zero/);
check('try:\n  assert 1\n  1.0\ncatch err:\n  0.0',/expected a boolean/);
check('try:\n  sum(i for i in 1..=2000001)\ncatch:\n  42',/Iteration budget exceeded/);
check('fn recursive(n: i64) -> i64:\n  return recursive(n+1)\ntry:\n  recursive(0)\ncatch:\n  2',/call depth exceeded/);
check(read('recover'),[0,2,4,10]);
console.log('PASS exceptions, exact stack, lexical scope, recursion, rollback, retry, nested rethrow, budget and depth errors');

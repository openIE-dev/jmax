import {readFileSync} from "node:fs";
import assert from 'node:assert/strict';
import {initSync,_eval,session_workspace,notebook_step} from './kernel.mjs';
initSync({module:readFileSync('./jmax_wasm_bg.wasm')});
const sample = `struct Voltage:
  value: float
struct Current:
  value: float
fn power(v: Voltage, i: Current) -> float:
  v.value * i.value
fn power(i: Current, v: Voltage) -> float:
  power(v, i)
let v = Voltage(4.0)
let i = Current(3.0)
[power(v, i), power(i, v)]`;
const missing = sample.replace('power(v, i),','power(i, i),');
const ambiguous = sample.replace('v: Voltage, i: Current','v: Voltage, i: Any').replace('i: Current, v: Voltage','i: Any, v: Current').replace('v.value * i.value','v.value').replace('  power(v, i)','  v.value');
const run = source => [
 JSON.parse(_eval(source)),
 JSON.parse(session_workspace(73,source)),
 JSON.parse(notebook_step(JSON.stringify({schema:'jmax.notebook.v1',cells:[{type:'code',source}]}),0,false,false))
];
for(const input of [sample,missing,ambiguous,sample]){
 for(const result of run(input)){
  if(input===sample){
   assert.equal(result.ok,true,JSON.stringify(result));
   assert.deepEqual((result.result??result).numeric,[12,12]);
  } else {
   assert.equal(result.ok,false);
   assert.match(result.error,input===missing?/No matching method/:/Ambiguous method/);
  }
 }
}
console.log("PASS typed method dispatch, missing/ambiguous diagnostics and recovery in WebAssembly, session and notebook");

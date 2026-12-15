import fs from 'node:fs';
import assert from 'node:assert/strict';
import * as j from '../kernel.mjs';
j.initSync({module:fs.readFileSync("jmax_wasm_bg.wasm")});
const {accepted,rejected}=JSON.parse(fs.readFileSync("result/regression.json"));
for(const test of rejected){
  const r=JSON.parse(j.workspace(test));
  assert(!r.ok && r.error,test);
}
for(const [test,value] of Object.entries(accepted)){
  assert.equal(JSON.parse(j.workspace(test)).result.numeric,value,test);
}
console.log("PASS invalid bounds, shapes, arities, size limits and recovery in WebAssembly");

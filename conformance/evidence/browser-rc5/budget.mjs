// Verify the limited module built from the same bytes the site distributes.
import assert from 'node:assert/strict';
import fs from 'node:fs';
const guard=fs.readFileSync('public/wasm/budget-v1.js');
const {boundedModule,parseReport}=await import('data:text/javascript;base64,'+guard.toString('base64'));
const bindings=fs.readFileSync('public/wasm/jmax_wasm.js');
const api=await import('data:text/javascript;base64,'+bindings.toString('base64'));
const src=fs.readFileSync('public/wasm/jmax_wasm_bg.wasm');
const input=src.buffer.slice(src.byteOffset,src.byteOffset+src.byteLength);
const runtime=await api.default({module_or_path:boundedModule(input)});
assert.throws(()=>runtime.memory.grow(4096),RangeError);
assert.throws(()=>boundedModule(input.slice(0,8)),/Missing/);
assert.throws(()=>parseReport(' '.repeat(48*1024*1024+1)),/Result exceeds/);
assert.equal(parseReport(api._eval('6*7')).value.trim(),'42');
console.log('WebAssembly memory ceiling, output cap and recovery PASS');

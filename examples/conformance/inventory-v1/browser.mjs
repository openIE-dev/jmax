import fs from 'node:fs';
import * as j from '../kernel.mjs';
const b=fs.readFileSync("jmax_wasm_bg.wasm");
j.initSync({module:b});
fs.writeFileSync("result/builtins.json",j.builtins());
const out={};
for (const [name,test] of Object.entries(JSON.parse(fs.readFileSync('result/controls.json')))){
 const v=JSON.parse(j.workspace(test.input));
 out[name]=v.ok?{numeric:v.result.numeric??null,type:v.result.type,value:v.result.value}:{error:v.error};
}
fs.writeFileSync("result/browser.json",JSON.stringify(out,null,2)+"\n");

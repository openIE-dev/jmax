import {readFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
const [js,wasm,...files]=process.argv.slice(2);
const j=await import(pathToFileURL(js));
j.initSync({module:readFileSync(wasm)});
const results={};
for (const f of files) {
 for(const [id,entry] of Object.entries(JSON.parse(readFileSync(f)))) {
   const text=JSON.stringify({schema:'jmax.notebook.v1',cells:[{type:'code',source:entry.input}]});
   const r=JSON.parse(j.notebook_step(text,0,true,false));
   results[id]=r.ok?r.result.numeric:{error:r.error};
 }
}
console.log(JSON.stringify(results));

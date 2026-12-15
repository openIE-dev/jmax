// Only install the exact Studio engine for this study. Keep existing files intact.
import {createHash} from 'node:crypto';
import {readFileSync,writeFileSync,existsSync} from 'node:fs';
const files=JSON.parse(readFileSync(new URL('./engine.json',import.meta.url),'utf8'));
for(const [remote,local] of [['jmax_wasm.js','engine.mjs'],['jmax_wasm_bg.wasm','jmax_wasm_bg.wasm']]){
 const path=new URL('./'+local,import.meta.url);
 const exists=existsSync(path);
 let bytes;
 if(exists)bytes=readFileSync(path);
 else{
  const res=await fetch('https://charlot-lang.dev/wasm/'+remote);
  if(!res.ok)throw Error('Download failed for '+remote);
  bytes=Buffer.from(await res.arrayBuffer());
 }
 if(createHash('sha256').update(bytes).digest('hex')!==files[remote])
  throw Error('Different engine for '+remote+'. Use the matching archived study kit.');
 if(!exists)writeFileSync(path,bytes,{flag:'wx'});
 console.log('Verified',local);
}

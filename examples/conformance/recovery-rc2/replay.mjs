import {chromium} from 'playwright';
import {readFileSync} from 'node:fs';
const browser=await chromium.launch();
try {
 const page=await browser.newPage();
 await page.goto('https://charlot-lang.dev/notebook/');
 const report=await page.evaluate(async (cases)=>{
   const loader='/wasm/jmax_wasm.8bb3c1a4815e.js',module='/wasm/jmax_wasm_bg.9d2d00e6641f.wasm';
   const wasm=await (await fetch(module)).arrayBuffer();
   const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',wasm)),b=>b.toString(16).padStart(2,'0')).join('');
   if(hash!=='9d2d00e6641f63ae956d8a736260e038f98f06debacb081e866de39893cc9707') throw Error('Unexpected kernel');
   const k=await import(loader);k.initSync({module:wasm});
   const results={};
   for(const [key,source] of Object.entries(cases)){
     const row=JSON.parse(k.notebook_step(JSON.stringify({schema:'jmax.notebook.v1',cells:[{type:'code',source}]}),0,true,false));
     results[key]=row.ok?row.result.numeric:row.error;
   }
   return {hash,results};
 },JSON.parse(readFileSync('inputs.json')));
 console.log(JSON.stringify(report,null,2));
} finally {await browser.close()}

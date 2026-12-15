import {readFileSync} from 'node:fs';
import {initSync,learn} from '../project/engine.mjs';
initSync({module:readFileSync(new URL('../project/jmax_wasm_bg.wasm',import.meta.url))});

export function execute(request){
 return JSON.parse(learn(JSON.stringify(request)));
}

if(import.meta.main || (process.argv[1] && (await import('node:url')).pathToFileURL(process.argv[1]).href===import.meta.url)){
 const read=path=>JSON.parse(readFileSync(path,'utf8'));
 try{
  const [first,second]=process.argv.slice(2);
  if(!first)throw Error('Use node run.mjs request.json or node run.mjs model.json batch.json');
  const request=second?{...read(second),op:'predict',model:read(first)}:read(first);
  console.log(JSON.stringify(execute(request),null,2));
 }catch(e){console.error(String(e));process.exitCode=1}
}

import fs from "node:fs";
import {pathToFileURL} from "node:url";
import {resolve} from "node:path";
const j = await import(pathToFileURL(resolve(process.argv[2])));
j.initSync({module:fs.readFileSync(process.argv[3])});
const all=JSON.parse(fs.readFileSync(0,"utf8")), values={};
for(const [id,source] of Object.entries(all)){
  const row=JSON.parse(j.workspace(source));
  if(!row.ok || row.result.numeric==null)throw Error(id+" "+JSON.stringify(row));
  values[id]=row.result.numeric;
}
console.log(JSON.stringify(values));

import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import {initSync,inspect_module,session_workspace} from './kernel.mjs';
import {decode,link,renameProject,remap} from './project.mjs';

const bytes=readFileSync('jmax_wasm_bg.wasm');
initSync({module:bytes});
const sha=v=>createHash('sha256').update(v).digest('hex');
const fixture=readFileSync('calibration.jmx');
const {files}=JSON.parse(fixture);
const read=f=>decode(f,JSON.parse(inspect_module(f.source)));
const graph=await link(files,files[0],read);
assert.deepEqual(graph.issues,[]);
assert.equal(graph.modules.length,3);
assert.equal(graph.symbols[0].text,'gain');
assert.equal(graph.symbols[0].line,2);
assert.equal(graph.symbols[0].col,4);
assert.equal(remap('failure at 3:7',graph.locations),'failure at 实验/校准/增益.jm:3:7');
const run=(id,source)=>{
 const r=JSON.parse(session_workspace(id,source));
 assert.equal(r.ok,true,JSON.stringify(r));
 return Number(r.result.value);
};
assert.equal(run(1,graph.source),20);
const {changes,count}=await renameProject(files,graph.symbols[0],'amplify',read);
assert.equal(count,3);
assert.equal(changes.size,3);
const after=files.map(f=>({...f,source:changes.get(f.name)??f.source}));
assert(after[0].source.includes('"📡 gain(5.0)"'));
assert(after[0].source.endsWith('# gain(9.0)'));
assert.equal(run(2,(await link(after,after[0],read)).source),20);
assert.equal(run(3,after[3].source),15);
after[2].source=after[2].source.replace('2.0','3.0');
assert.equal(run(4,(await link(after,after[0],read)).source),45);
for(const [i,source,issue] of [[2,'include("convert.jm")','cycle'],[2,'let payload = 123','declarations'],[0,'include("https://example.com/a")','relative'],[0,'include("../outside.jm")','relative'],[0,'include("missing.jm")','Missing'],[0,'include("校准/convert.jm")\nlet x = (','']]){
 const bad=structuredClone(files);bad[i].source=source;
 const check=await link(bad,bad[0],read);
 assert(check.issues.length>0&&check.issues[0].message.includes(issue),JSON.stringify(check.issues));
}
for(const name of ['convert','x','fn','new name'])await assert.rejects(renameProject(files,graph.symbols[0],name,read));
const shadow=structuredClone(files);shadow[0].source+='\nfn masked(gain:f64):\n    return gain';
await assert.rejects(renameProject(shadow,graph.symbols[0],'amplify',read),/disambiguate/);
console.log('WASM',sha(bytes));
console.log('PROJECT',sha(fixture));
console.log('PASS Unicode paths, 3 files, 3 references, 20 W, 15 W isolated, 45 W recalibrated, 6 diagnostics and 5 rename guards');

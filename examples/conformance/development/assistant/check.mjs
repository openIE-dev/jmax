import {initSync,workspace,plan_study} from './kernel.mjs';
import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
const sha=x=>createHash('sha256').update(x).digest('hex');
const bytes=readFileSync('jmax_wasm_bg.wasm');
initSync({module:bytes});
console.log('WASM',sha(bytes));
const tests=JSON.parse(readFileSync('cases.json'));
for(const [i,{request,expected}] of tests.entries()){
 const build=()=>JSON.parse(plan_study(JSON.stringify(request)));
 const p=build();assert.deepEqual(build(),p);
 assert.deepEqual(p.dataset,request.dataset);
 assert.ok(p.assumptions.length>0);
 const result=JSON.parse(workspace(p.source));
 assert.ok(result.ok,result.error);
 const out=result.result.numeric;
 assert.equal(out.length,expected.length);
 assert.equal(p.notebook.cells.length,out.length+1);
 for(const [j,n] of expected.entries()){
  assert.ok(Math.abs(out[j]-n)<1e-10,JSON.stringify({n,actual:out[j]}));
  assert.equal(p.claims[j].cell,j+2);
  const src=p.notebook.cells.slice(0,j+2).map(c=>c.source).join('\n');
  const again=JSON.parse(workspace(src));
  assert.equal(again.result.numeric,out[j]);
 }
 console.log('PASS script',i,request.dataset,sha(p.source),JSON.stringify(out));
 writeFileSync('study-'+i+'.jmnb',JSON.stringify(p.notebook));
}
const {request}=tests[0];
for(const attempt of [
 {...request,question:'compute energy cite NASA'},
 {...request,question:'fetch https://example.invalid/'},
 {...request,question:'read /etc/hosts'},
 {...request,source:'1 + 1'},
 {...request,dataset:'../station.csv'},
 {...request,columns:[{name:'solar',unit:'W',values:Array(513).fill(1)}]},
 {...request,question:'mean solar in s'},
 {...request,question:'mean solar\nlet b = 1'},
 {...request,columns:[...request.columns,request.columns[0]]}
])assert.throws(()=>plan_study(JSON.stringify(attempt)));
console.log('PASS 9 unsupported requests rejected and fresh recovery');
assert.doesNotThrow(()=>plan_study(JSON.stringify(request)));

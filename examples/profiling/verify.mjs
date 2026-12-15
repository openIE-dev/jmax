import {readFileSync} from "node:fs";
import assert from 'node:assert/strict';
import {initSync,profile_workspace,session_workspace,notebook_step} from './kernel.mjs';
initSync({module:readFileSync('./jmax_wasm_bg.wasm')});
const compare=(source,reset)=>JSON.parse(profile_workspace(source,reset));
const workspace=(source)=>JSON.parse(session_workspace(21,source));
const observed=({result,variables,figures})=>({result,variables,figures});
const input='let gain = 3.0\nlet v = linspace(1.0,8.0,1024)\nlet p = v .* v\nmean(p)';
const reference=workspace(input);
for (const source of [input,'fn square(x: float) -> float:\n  x * x\nfn main():\n  square(4.0) + square(3.0)','let v = ['+Array.from({length:120},(_,i)=>i+'.0').join(',')+']\nmean(v)']){
 const normal=JSON.parse(session_workspace(22,source));
 assert(normal.ok,normal.error);
 for(const reset of [true,false]){
  const run=compare(source,reset);
  assert.deepEqual(observed(run.report),observed(normal));
  assert(run.elapsedMs>=run.total.ms-1e-6&&run.total.ms>=0);
  assert(run.total.allocations>0&&run.total.bytes>0&&run.nodes.length>0);
  for(const key of ['ms','bytes','allocations']){
   const sum=run.nodes.reduce((s,n)=>s+n.cost[key],run.other[key]);
   assert(Math.abs(sum-run.total[key])<1e-6);
  }
  console.log(reset?'fresh':'repeat',run.nodes.length,run.omittedNodes,run.report.session?.reused, [...new Set(run.nodes.map(n=>n.function))]);
  if(reset&&source.includes('square')) assert(run.nodes.some(n=>n.function==='square'));
  if(reset&&source.length>250) assert(run.nodes.length===64&&run.omittedNodes>0);
 }
}
assert.throws(()=>compare('let bad =',false));
assert.equal(compare(input,false).report.session.reused,0);
const user=workspace(input);
assert.deepEqual(observed(reference),observed(user));assert(user.session.reused>0);
console.log('PASS profile reconciliation, nested calls, truncation, workspace isolation and recovery');

// For x_i = 1 + 7i/(n-1), E[x^2] follows from the sums of i and i^2.
import {createHash} from 'node:crypto';
const book=readFileSync(new URL('solar.jmnb',import.meta.url),'utf8');
const script=readFileSync(new URL('solar.jm',import.meta.url),'utf8');
const prefix=i=>JSON.parse(notebook_step(book,i-1,false,true)).source;
const n=1024, squareMean=8+49*(2*n-1)/(6*(n-1));
const fingerprints=new Map();
for(const [key,src,expected] of [
  ['first',prefix(2),squareMean],['main',prefix(3),2],['end',prefix(4),3*squareMean],
  ['first',script.slice(0,script.indexOf('# %%')),squareMean],['end',script,3*squareMean]
]){
 for(const reset of [true,false]){
  const {report:r}=compare(src,reset);
  assert(Math.abs(r.result.numeric-expected)<1e-12);
  const hash=createHash('sha256').update(JSON.stringify([r.result,r.variables,r.figures])).digest('hex');
  if(!fingerprints.has(key)){
   console.log('REFERENCE',key,hash);
   fingerprints.set(key,hash);
  }
  assert.equal(hash,fingerprints.get(key));
 }
}
console.log('PASS five source scopes, two passes each, analytical mean-square and standalone main');

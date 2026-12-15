import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import {initSync,format_module,_eval,session_workspace} from './kernel.mjs';

const bytes=readFileSync('jmax_wasm_bg.wasm');
initSync({module:bytes});
const sha=v=>createHash('sha256').update(v).digest('hex');
const read=name=>readFileSync(name,'utf8');
const position=p=>p.line+':'+p.col;
const parse=source=>JSON.parse(format_module(source));
const replay=(src,changes)=>{
 let from=0,text='';
 for(const {from:start,to,insert} of changes){
  assert(from<=start && start<=to && to<=src.length);
  assert(/^[ \t]*$/.test(src.slice(start,to)) && /^ *$/.test(insert));
  text+=src.slice(from,start)+insert;
  from=to;
 }
 return text+src.slice(from);
};
function check(src){
 const a=parse(src), b=parse(a.source);
 assert.equal(replay(src,a.edits),a.source);
 assert.equal(a.source,b.source);
 assert.deepEqual(b.edits,[]);
 assert.deepEqual(a.anchors.map(x=>x.formatted),b.anchors.map(x=>x.original));
 for(const {original,formatted} of a.anchors)assert.equal(original.line,formatted.line);
 for(const {original,formatted} of b.anchors)assert.deepEqual(original,formatted);
 return a;
}
console.log('WASM',sha(bytes));
const corpus=JSON.parse(read('corpus.json'));
assert.equal(Object.keys(corpus).length,56);
let count=0,edits=0;
for(const [name,src] of Object.entries(corpus)){
 const f=check(src);
 count+=f.anchors.length;
 edits+=f.edits.length;
 console.log('MODULE',name,sha(src),sha(f.source),f.anchors.length,f.edits.length);
}
console.log('PASS 56 modules',count,'anchors',edits,'edits, UTF-16 replay and second pass');
const sample=read('calibration.jm');
assert.equal(check(sample).source,read('expected.jm'));
assert.equal(check(sample.replaceAll('\n','\r\n')).source,read('expected.jm').replaceAll('\n','\r\n'));
assert.match(check(read('declarations.jm')).source,/import engineering\.receiver as rx\ntype Gain = f64\nstruct Reading:\n  value: f64/);
const run=s=>JSON.parse(_eval(s));
function numeric(src,expected){
 const out=check(src);
 for(const code of [src,out.source]){
  const direct=run(code);
  assert.equal(direct.ok,true,direct.error);
  assert.deepEqual(direct.numeric,expected);
  const workspace=JSON.parse(session_workspace(509,code));
  assert.equal(workspace.ok,true,workspace.error);
  assert.deepEqual(workspace.result.numeric,expected);
 }
}
numeric(sample,[10,6,4]);
numeric(read('recover.jm'),[2,4,2]);
numeric('let A=[1,2;3,4]\nA*A',[[7,10],[15,22]]);
numeric('let A=[[1,2],[3,4]]\nA*A',[[7,10],[15,22]]);
for(let i=-128;i<=128;i++){
 const x=(i/8).toFixed(3);
 const source='fn   gain(x:f64) -> f64:\n'+(i%2?'\t':'   ')+'return x*1.25-0.5\nlet   reading='+x+'\n[gain(reading),reading^2]';
 numeric(source,[i/8*1.25-.5,(i/8)**2]);
}
console.log('PASS 257 generated inputs in direct and workspace evaluation, matrix equivalence, recovery, calibration and declarations');
const raw=read('diagnostics.jm');
const {source,anchors}=check(raw);
const before=run(raw),after=run(source);
assert.equal(before.ok,false);
assert.equal(after.ok,false);
assert.match(before.error,/required at 2:5 .*positive input\s+called from scale at 6:13\s+called from script at 8:1/);
assert.match(after.error,/required at 2:3 .*positive input\s+called from scale at 6:10\s+called from script at 8:1/);
const back=after.error.replace(/\d+:\d+/g,p=>position(anchors.find(a=>position(a.formatted)===p).original));
assert.equal(back,before.error);
console.log('PASS exact diagnostic remap',JSON.stringify({before:before.error,after:after.error}));
for(const bad of [read('invalid.jm'),'let x="open','[1;2,3]','[1,2;3]','let a=[1;;3]']){
 assert.throws(()=>parse(bad),/parse error|Unclosed string/);
}
assert.throws(()=>parse(read('invalid.jm')),/at 1:23/);
numeric(sample,[10,6,4]);
console.log('PASS 5 rejected inputs and subsequent recovery');

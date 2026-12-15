import {execFileSync,spawnSync} from 'node:child_process';
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
const read=name=>readFileSync(name,'utf8');
const run=(...args)=>execFileSync(process.execPath,['run.mjs',...args],{encoding:'utf8'});
const sha=s=>createHash('sha256').update(s).digest('hex');
const doc=JSON.parse(read('station.jmdp')),script=read('station.jmds');
assert.deepEqual(JSON.parse(run('station.jmds','project')),doc);
assert.equal(run('station.jmdp','script'),script);
assert.deepEqual(JSON.parse(run('station.jmds','graph')),JSON.parse(run('station.jmdp','graph')));
const version=['--version','Commissioning'];
const base=['--set',''];
for(const file of ['station.jmdp','station.jmds']){
 for(const [key,parameters] of [['overcast',[]],['base',base],['pilot',version],['events',[]]]){
  const csv=run(file,key==='events'?'events':'scopes',...parameters);
  assert.equal(csv,read(key+'.csv'));
  console.log('PASS script',file,key,sha(csv));
 }
}
const changed=script.replace('"b1.value":48.0','"b1.value":72.0');
assert.notEqual(changed,script);
import {initSync,model_project} from './engine.mjs';
initSync({module:readFileSync('./jmax_wasm_bg.wasm')});
const {time,scopes}=JSON.parse(model_project(changed,'run'));
const edited=['time_s,b4,b5',...time.map((t,i)=>[t,scopes.b4[i],scopes.b5[i]].join(','))].join('\n')+'\n';
assert.equal(edited,read('edited.csv'));
console.log('PASS script edited',sha(edited));
for(const [flag,label] of [['--version','stale'],['--set','missing']]){
 const result=spawnSync(process.execPath,['run.mjs','station.jmds','scopes',flag,label],{encoding:'utf8'});
 assert.equal(result.status,1);assert.equal(result.stdout,'');assert.match(result.stderr,/Unknown/);
}
console.log('PASS script round trip and unknown parameter and version rejections');

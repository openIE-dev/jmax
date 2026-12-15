// A second implementation checks signatures and identities using Node's
// native key API before running the application replay on the historical data.
import assert from 'node:assert/strict';
import {createPublicKey,createHash,verify} from 'node:crypto';
import {execFileSync,spawnSync} from 'node:child_process';
import {tmpdir} from 'node:os';
import {mkdtempSync,readFileSync,writeFileSync,rmSync} from 'node:fs';
import {join} from 'node:path';

const sha=bytes=>createHash('sha256').update(bytes).digest('hex');
const raw=x=>Buffer.from(JSON.stringify(x));
const key=s=>{
 const bytes=Buffer.from(s,'hex');
 assert.equal(bytes.length,65);assert.equal(bytes[0],4);
 return createPublicKey({key:{kty:'EC',crv:'P-256',x:bytes.subarray(1,33).toString('base64url'),
  y:bytes.subarray(33).toString('base64url')},format:'jwk'});
};
function signature(person,entry){
 assert(verify('sha256',raw(entry.body),{key:key(person),dsaEncoding:'ieee-p1363'},Buffer.from(entry.sig,'hex')));
}
const lock=JSON.parse(readFileSync('lock.json','utf8'));
const path=process.argv[2]||'marker.jmh';
const archive=JSON.parse(readFileSync(path,'utf8'));
const pinned=process.argv[3]||lock.head;
const {log,...header}=archive;
assert.equal(header.env,lock.env);
assert.equal(header.format,'jmax.history.v1');
const ids=[sha(raw(header))];
for(const entry of log){
 signature(header.owner,entry);
 assert.equal(entry.body.prev,ids.at(-1));
 ids.push(sha(raw(entry.body)));
}
assert.equal(ids.at(-1),pinned);
assert.deepEqual(log.map(e=>e.body.kind),['start','permission','save','merge','permission','restore']);
const grant=log[1].body,merge=log[3].body,proposal=merge.proposal;
assert.equal(grant.role,'editor');
assert.notEqual(grant.key,header.owner);
signature(grant.key,proposal);
assert.equal(proposal.body.author,grant.key);
assert.equal(proposal.body.prev,ids[2]);assert.equal(proposal.body.grant,ids[2]);
assert.deepEqual(merge.choices,['remote']);
assert.equal(log[4].body.key,grant.key);assert.equal(log[4].body.role,'reader');
assert.equal(log[5].body.target,ids[1]);
const tmp=mkdtempSync(join(tmpdir(),'replay-'));
try{
 const engine=join(tmp,'engine.mjs');
 const bytes=readFileSync(process.argv[4]||'jmax-replay.mjs');
 assert.equal(sha(bytes),lock.runtime,'Use the exact saved offline engine');
 writeFileSync(engine,bytes);
 const run=(revision,...options)=>JSON.parse(execFileSync(process.execPath,
  [engine,path,pinned,String(revision),...options],{encoding:'utf8',timeout:45000}));
 const outputs=[1,2,3,4,5,6].map(k=>{
  const row=run(k);
  assert.equal(row.id,ids[k]);assert.equal(row.head,pinned);assert.equal(row.env,lock.env);
  assert.equal(row.project,ids[0]);assert.equal(row.revision,k);
  return row.values.at(-1)[1];
 });
 assert.deepEqual(outputs,[30,30,14,12,12,30]);
 const old=run(4,'--source');
 assert.equal(old.schema,'jmax.notebook.v1');
 assert.deepEqual(old.cells.map(c=>c.source),['let watts = 4.0','let seconds = 12.0','let cap = 60.0','cap - watts * seconds']);
 const corrupt=structuredClone(archive);corrupt.log[3].body.choices=['local'];
 const tampered=join(tmp,'changed.jmh');writeFileSync(tampered,raw(corrupt));
 const denied=spawnSync(process.execPath,[engine,tampered,pinned],{encoding:'utf8',timeout:45000});
 assert.notEqual(denied.status,0);assert.match(denied.stderr,/Signature mismatch/);
 console.log(JSON.stringify({system:process.platform,arch:process.arch,node:process.version,head:pinned,
  results:outputs,signatures:log.length+1,restored:old.cells.map(c=>c.source),alteredMerge:'rejected'}));
}finally{rmSync(tmp,{recursive:true,force:true})}

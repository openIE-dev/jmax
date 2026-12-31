// Verify the fixed signed marker archive, then replay its six revisions with the new native runner.
import assert from 'node:assert/strict';
import {createPublicKey,createHash,verify} from 'node:crypto';
import {execFileSync} from 'node:child_process';
import {readFileSync} from 'node:fs';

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
const path="marker.jmh";
const archive=JSON.parse(readFileSync(path,'utf8'));
const pinned="2739f2ee1c1978776be56da15fbde37697b19943774fcd6d36920d859ef1b708";
assert.equal(lock.head,pinned);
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
// Specific to this signed four-cell example. Apply the recorded conflict choice.
const initial=log[0].body.cells;
const local=log[2].body.cells;
const remote=proposal.body.cells;
for(const cells of [local,remote]) assert.deepEqual(cells.map(c=>c.id),initial.map(c=>c.id));
let conflicts=0;
const resolved=initial.map(({source},i)=>{
 if(remote[i].source===source) return local[i];
 if(local[i].source===source || local[i].source===remote[i].source) return remote[i];
 return merge.choices[conflicts++]==='remote'?remote[i]:local[i];
});
assert.equal(conflicts,merge.choices.length);
const values=[];
for(const cells of [initial,initial,local,resolved,resolved,initial]){
 const source=cells.map(c=>c.source).join('\n');
 const msg=JSON.stringify({op:'replace',source})+'\n';
 const row=JSON.parse(execFileSync(process.argv[2],['--isolate','--','session','--json'],
   {input:msg,timeout:15000,encoding:'utf8',env:{PATH:''}}));
 assert(row.ok);
 values.push(row.result.numeric);
}
assert.deepEqual(values,[30,30,14,12,12,30]);
console.log('PASS marker',JSON.stringify(values));

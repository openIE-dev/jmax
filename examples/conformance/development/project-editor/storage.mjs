import {backups} from './backups.mjs';
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
const fixture=JSON.parse(readFileSync(new URL('./calibration.jmx',import.meta.url)));
const store=fixture.schema;
const newer={...fixture,active:2},updated={...fixture,active:3};
const parse=text=>JSON.parse(text).files;
const memory=new Map();
let denied;
globalThis.localStorage={
 getItem(k){return memory.get(k)??null},
 setItem(k,v){
  if(denied===k)throw Error('Quota exhausted');
  memory.set(k,v);
 }
};
const fresh=()=>backups(store,parse);
memory.set(store,JSON.stringify(fixture));
const session=fresh();
assert.deepEqual(session.startup().project,fixture);
session.save(fixture);session.checkpoint(fixture);session.save(newer);
session.checkpoint(newer,true);
assert.deepEqual(session.options().map(o=>o.project),[fixture,fixture,newer]);
const before=memory.get(store);
for(const suffix of ['.previous','']){
 denied=store+suffix;
 assert.throws(()=>session.save(updated),/Quota/);
 assert.equal(memory.get(store),before);
 assert.deepEqual(fresh().startup().project,newer);
}
denied=store+'.manual';
assert.throws(()=>session.checkpoint(updated),/Quota/);
assert.deepEqual(session.options()[0].project,fixture);
denied=store+'.damaged';
memory.set(store,'malformed');
const unsafe=fresh();
assert.deepEqual(unsafe.startup().project,newer);
assert.throws(()=>unsafe.save(updated),/paused/);
assert.equal(unsafe.original(),'malformed');
assert.equal(memory.get(store),'malformed');
denied=null;
memory.clear();memory.set(store,'damaged primary');
const orphan=fresh();
assert.equal(orphan.startup().project,undefined);
assert.throws(()=>orphan.save(fixture),/paused/);
assert.equal(orphan.original(),'damaged primary');
assert.equal(memory.get(store),'damaged primary');
console.log('PASS 4 blocked storage writes, independent checkpoints and unrecoverable primary preserved');

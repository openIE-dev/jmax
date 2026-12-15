import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {compile} from './generate.mjs';
const read=file=>readFileSync(file,'utf8');
const source=read('../hybrid/sampled.jmdg');
const original=compile(source);
const run=mutate=>{
 const model=JSON.parse(source);
 mutate(model,model.blocks);
 return compile(JSON.stringify(model));
};
assert.equal(run(g=>{g.blocks.reverse();g.wires.reverse()})['controller.rs'],original['controller.rs']);
assert.equal(run((g,b)=>{b[0].value=100;b[5].value=-7})['controller.rs'],original['controller.rs']);
assert.notEqual(run((g,b)=>b[3].value=0.25)['controller.rs'],original['controller.rs']);
assert.notEqual(run((g,b)=>b[1].period=0.4)['controller.rs'],original['controller.rs']);
for(const change of [
 (g,b)=>b[4].period=0,
 (g,b)=>b[1].period=0.3000000001,
 (g,b)=>b[4].unit='W',
 (g,b)=>b[3].factor='s',
 g=>g.wires[2].from='b1',
 g=>g.wires.pop(),
 g=>g.blocks.push({...g.blocks[0],id:'b12'}),
 g=>g.steps=47,
])assert.throws(()=>run(change));
for(const file of ['../hybrid/hybrid.jmdg','../project/station.jmdp','../project/station.jmds']){
 assert.throws(()=>compile(read(file)),/integrator/);
}
console.log('PASS generator 4 dependency checks, 11 unsupported or malformed graphs rejected');

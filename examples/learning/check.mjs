import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {execute} from './run.mjs';

function compare(actual,expected){
 if(typeof expected==='number'){
  assert(Number.isFinite(actual)&&Math.abs(actual-expected)<=1e-10*Math.max(1,Math.abs(expected)),actual+' vs '+expected);
 }else if(expected&&typeof expected==='object'){
  assert.equal(Array.isArray(actual),Array.isArray(expected));
  assert.deepEqual(Object.keys(actual).sort(),Object.keys(expected).sort());
  for(const key of Object.keys(expected))compare(actual[key],expected[key]);
 }else assert.equal(actual,expected);
}

for(const name of ['ridge','logistic','kmeans']){
 const load=suffix=>JSON.parse(readFileSync(new URL('./'+name+suffix+'.json',import.meta.url),'utf8'));
 const req=load(''),out=execute(req);
 assert.deepEqual(out,execute(req));
 compare(out,load('-report'));
 const model=load('-model');
 compare(execute({op:'inspect',model}),out.model);
 const predict={op:'predict',model,...JSON.parse(readFileSync(new URL('batch.json',import.meta.url),'utf8'))};
 const result=execute(predict);
 compare(result,load('-prediction'));
 compare(result,execute({...predict,features:req.features,rows:req.rows.slice(0,9)}));
 const bad=[{features:['x','y','z']},{features:['bus_V','bus_V','cell_°C']},
            {rows:[[12,20]]},{rows:[[12,20,40,0]]},{rows:[]},{model:{...model,scale:[1]}}];
 for(const edit of bad)assert.throws(()=>execute({...predict,...edit}));
 assert.deepEqual(result,execute(predict));
 console.log('PASS portable',name,'native agreement, reversed names, 6 rejections, recovery');
}

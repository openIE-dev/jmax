import {chromium} from 'playwright';
import fs from 'node:fs';
import assert from 'node:assert/strict';
const browser=await chromium.launch();
try{
 for(const width of [390,1350]){
  const p=await browser.newPage({viewport:{width,height:880}});
  await p.goto('https://charlot-lang.dev/studio/');
  await p.waitForSelector('#run:enabled');
  if(width===390)await p.click('button[data-pane=side]');
  await p.click('#dm-open');await p.waitForSelector('#dm-status.ok');
  for(const name of ['loop','custom','solar']){
   const src=fs.readFileSync(name+'.jmdg','utf8');
   await p.setInputFiles('#dm-file',name+'.jmdg');
   await p.waitForFunction(expected=>document.querySelector('#dm-name').value===expected&&document.querySelector('#dm-status.ok'),JSON.parse(src).name);
   for(const [id,ref] of [['save',src],['export',fs.readFileSync(name+'.csv','utf8')]]){
    const [dl]=await Promise.all([p.waitForEvent('download'),p.click('#dm-'+id)]);
    const text=fs.readFileSync(await dl.path(),'utf8');
    if(id==='save')assert.deepEqual(JSON.parse(text),JSON.parse(ref));
    else {assert.equal(text,ref);fs.writeFileSync(name+'-'+width+'.csv',text)}
   }
   console.log('PASS published model',width,name);
  }
  await p.close();
 }
}finally{await browser.close()}

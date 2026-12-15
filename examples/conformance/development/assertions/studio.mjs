import {chromium} from 'playwright';
import assert from 'node:assert/strict';
const browser=await chromium.launch();
try{
 for(const width of [390,1350]){
  const page=await browser.newPage({viewport:{width,height:944}});
  page.setDefaultTimeout(12000);
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  await page.goto('https://charlot-lang.dev/studio/');
  await page.waitForSelector('#run:enabled',{state:'attached'});
  for(const name of ['ratio.jm','valid.jm']){
   await page.setInputFiles('#upload',name);
   await page.waitForFunction(n=>document.querySelector('#filename').textContent===n,name);
   if(width===390)await page.click('button[data-pane="edit"]');
   await page.click('#run');
   await page.waitForFunction(()=>!document.querySelector('#run').disabled);
   const text=await page.locator('#output').textContent();
   const value=text.slice(text.lastIndexOf(name));
   if(name==='ratio.jm'){
    assert.match(value,/Assertion failed in ratio at 2:3 · positive/);
    assert(!value.includes('-4.0'));
   }else{
    assert.match(value,/4\.0/);
    assert(!value.includes('Assertion failed'));
   }
  }
  assert.deepEqual(errors,[]);
  console.log('PASS Studio upload, diagnostic, no rejected value and next run',width);
  await page.close();
 }
}finally{await browser.close()}

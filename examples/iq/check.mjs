import {chromium} from 'playwright';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import crypto from 'node:crypto';
const sha=path=>crypto.createHash('sha256').update(fs.readFileSync(path)).digest('hex');
const browser=await chromium.launch();
try{
 for(const width of [390,1350]){
  const page=await browser.newPage({viewport:{width,height:880}});
  await page.goto('https://charlot-lang.dev/studio/');
  await page.waitForSelector('#run:enabled');
  if(width===390)await page.click('button[data-pane="side"]');
  await page.click('#iq-open');
  for(const f of ['two-tone.jsonl','serial.jsonl']){
   await page.setInputFiles('#iq-file',f);
   await page.waitForSelector('#iq-replay:enabled');
   await page.waitForFunction(()=>document.querySelector('#iq-count').innerText==='24');
   if(f==='serial.jsonl'){
    await page.click('#iq-cal summary');
    for(const [j,id] of ['di','dq','gi','gq','skew'].entries())await page.fill('#iq-'+id,String([4,-3,.02,.012,10][j]));
    await page.click('#iq-apply');
    await page.waitForSelector('#iq-replay:enabled');
   }
   await page.click('#iq-replay');
   await page.waitForSelector('#iq-start:enabled');
   assert.equal(await page.innerText('#iq-lost'),'512');
   assert.equal(await page.innerText('#iq-peak'),'-128 Hz');
   const [d]=await Promise.all([page.waitForEvent('download'),page.click('#iq-csv')]);
   const bins=fs.readFileSync(await d.path(),'utf8').trim().split('\n').slice(1).map(r=>Number(r.split(',').at(-1)));
   assert.equal(bins.length,256);
   const frame=JSON.parse(fs.readFileSync(f,'utf8').split('\n').at(-2));
   for(const idx of [120,155]){
    let re=0,im=0,sum=0;
    for(let j=0;j<256;j++){
     const a=10*Math.PI/180,w=.5-.5*Math.cos(2*Math.PI*j/255);
     const i=(frame.iq[2*j]-4)*.02,q=((frame.iq[2*j+1]+3)*.012-i*Math.sin(a))/Math.cos(a);
     const phase=2*Math.PI*(idx-128)*j/256;
     re+=w*(i*Math.cos(phase)+q*Math.sin(phase));
     im+=w*(q*Math.cos(phase)-i*Math.sin(phase));
     sum+=w;
    }
    const expected=20*Math.log10(Math.hypot(re,im)/sum);
    console.log('BIN',idx,bins[idx],expected);
    assert(Math.abs(bins[idx]-expected)<1e-8);
   }
   console.log('PASS capture',width,f,sha(f),bins[120],bins[155]);
  }
  await page.close();
 }
}finally{await browser.close()}

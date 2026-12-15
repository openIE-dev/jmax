import {chromium} from 'playwright';
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
const browser=await chromium.launch();
try {
 for(const width of [390,1350]){
  const page=await browser.newPage({viewport:{width,height:width===390?844:944},acceptDownloads:true});
  const pane=async name=>{if(width===390)await page.click('button[data-pane="'+name+'"]')};
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto('https://charlot-lang.dev/studio/');
  await page.waitForSelector('#run:enabled',{state:'attached'});
  await page.setInputFiles('#upload',{name:'transient.jm',mimeType:'text/plain',buffer:readFileSync('signal.jm')});
  await page.waitForFunction(()=>document.querySelector('#filename').textContent==='transient.jm');
  await pane('edit');await page.click('#run');
  await page.waitForFunction(()=>!document.querySelector('#run').disabled);await pane('plot');
  const chart=page.locator('#content .chart svg');
  await chart.waitFor();
  const result=await chart.evaluate(s=>{
    const p=[...s.querySelector('polyline').points];
    const max=p.reduce((i,q)=>q.y<i.y?q:i,p[0]);
    return {vertices:p.length,estimatedPeak:Math.round(999999*(max.x-p[0].x)/(p.at(-1).x-p[0].x)),
      keyboardTabIndex:s.tabIndex,dataTables:document.querySelectorAll('#content table').length,
      buttons:[...document.querySelectorAll('#plot button')].map(b=>b.title||b.textContent).filter(Boolean)}
  });
  const [download]=await Promise.all([page.waitForEvent('download'),page.click('#export')]);
  const svg=readFileSync(await download.path(),'utf8');
  assert.equal(result.estimatedPeak,501237);
  assert.deepEqual(errors,[]);
  console.log(JSON.stringify({width,...result,hasTitle:svg.includes('Transient capture'),hasDescription:svg.includes('<desc'),bytes:svg.length}));
  await page.close()
 }
}finally{await browser.close()}

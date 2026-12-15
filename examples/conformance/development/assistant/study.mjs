import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const hash=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
export async function study(browser,home,width){
 const p=await browser.newPage({viewport:{width,height:920},acceptDownloads:true});
 p.setDefaultTimeout(13000);
 const errors=[],requests=[];
 p.on('pageerror',e=>errors.push(e.message));
 p.on('request',r=>requests.push(r.url()));
 const action=label=>p.locator('#study').getByRole('button',{name:label,exact:true}).click();
 const status=()=>p.textContent('#study-status');
 async function run(){
  await p.click('#study-start');
  await p.waitForSelector('#study-start:enabled',{state:'attached'});
  assert.match(await status(),/agree/);
 }
 async function save(label){
  const [f]=await Promise.all([p.waitForEvent('download'),action(label)]);
  return JSON.parse(readFileSync(await f.path()));
 }
 async function replay(record){
  await p.setInputFiles('#study-receipt',{name:'test.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(record))});
  await p.waitForFunction(()=>/reproduced|mismatch|changed receipt|Invalid/.test(document.querySelector('#study-status').textContent));
 }
 try{
  await p.goto(home+'/studio/');await p.waitForSelector('#run:enabled',{state:'attached'});
  if(width<900)await p.click('button[data-pane="side"]');
  await p.click('#study-open');
  const list=[];
  for(const [name,expected] of [['Energy',[17]],['Signal',[-5,7,16]],['Delivery',[50,.01]],['Statistics',[1.5,1.2,2.3]]]){
   await action(name);await run();
   const packet=await save('Save receipt'),r=packet.evidence;
   assert.equal(hash(r),packet.checksum);assert.equal(r.results.length,expected.length);
   assert.equal(r.plan.assumptions.length>=2,true);
   assert.deepEqual(await save('Notebook'),r.plan.notebook);
   for(const [i,x] of r.results.entries()){
    assert.ok(Math.abs(x.value-expected[i])<1e-9);assert.equal(x.run_id,r.run_id);
    assert.equal(x.data_sha256,hash([r.request.dataset,r.request.columns]));
    assert.equal(x.source_sha256,hash(r.plan.source));assert.equal(x.dataset,r.request.dataset);
    assert.equal(x.cell_sha256,hash(r.plan.notebook.cells[i+1].source));
    assert.equal(x.prefix_sha256,hash(r.plan.notebook.cells.slice(0,i+2).map(c=>c.source+'\n').join('')));
    assert.equal(x.cell,i+2);assert.deepEqual(x.rows,[1,3]);
   }
   assert.ok(await p.locator('#study').evaluate(d=>d.scrollWidth<=d.clientWidth+1));
   if(name==='Delivery')await p.screenshot({path:'assistant-'+width+'.png'});
   list.push(packet);
  }
  await p.setInputFiles('#study-file',{name:'field.csv',mimeType:'text/csv',buffer:Buffer.from('solar[mW],duration[s]\n2300,5\n4750,1\n500,2\n')});
  await p.waitForFunction(()=>document.querySelector("#study-name").value==="field.csv");
  await p.fill('#study-q','Compute total energy from solar in J cite field.csv');
  await run();
  const original=await save('Save receipt');
  assert.equal(original.evidence.results[0].value,17.25);list.push(original);
  await p.fill('#study-q','mean solar cite NASA');
  assert.equal(await p.locator('.study-line').count(),0);
  await p.click('#study-start');await p.waitForSelector('#study-start:enabled',{state:'attached'});
  assert.match(await status(),/Unsupported citation/);
  await replay(original);assert.match(await status(),/reproduced/);
  const copy=await save('Save receipt');assert.notEqual(copy.evidence.run_id,original.evidence.run_id);
  assert.equal(copy.evidence.results[0].value,17.25);
  const fake=structuredClone(original);fake.evidence.results[0].value=9000;
  await replay(fake);assert.match(await status(),/changed receipt/);
  fake.checksum=hash(fake.evidence);await replay(fake);assert.match(await status(),/mismatch/);
  assert.equal(await p.locator('.study-line').count(),0);
  assert.match(await p.textContent('#study-out'),/Calculation record/);
  writeFileSync('study-'+width+'.json',JSON.stringify(list));
  console.log('Study provenance PASS',width,'cells, dataset, units, run, receipt replay, fabricated results and unsupported citation denied');
  await action('Signal');
  await p.fill('#study-q','mean signal in W');
  await p.click('#study-start');await p.waitForSelector('#study-start:enabled',{state:'attached'});
  assert.match(await status(),/convert/);
  for(const q of ['read /etc/hosts','fetch https://example.invalid/sample','let x = 8','signal margin above -100 dBm; run()']){
   await p.fill('#study-q',q);await p.click('#study-start');
   await p.waitForSelector('#study-start:enabled',{state:'attached'});
   assert.equal(await p.locator('.study-line').count(),0);
   assert.match(await status(),/cannot interpret|Unsupported|quantity|quantities/);
  }
  assert.ok(!requests.some(x=>x.includes('example.invalid')));
  await p.fill('#study-data','solar[W]\n'+'1\n'.repeat(513));await p.click('#study-start');
  assert.match(await status(),/512/);
  await action('Energy');
  await p.evaluate(()=>{document.querySelector('#study-start').click();document.querySelector('#study-stop').click()});
  assert.match(await status(),/Cancelled/);await run();assert.equal(await p.locator('.study-line').count(),1);
  if(width===1350){
   // Stall only the worker's fixed engine download. Confirm real-time termination and a clean retry.
   const route='**/wasm/jmax_wasm_bg.*.wasm';
   let stalled=false;
   const hold=async r=>{stalled=true;await new Promise(resolve=>setTimeout(resolve,10800));await r.abort().catch(()=>{})};
   await p.context().route(route,hold);
   await p.click('#study-start');
   await p.waitForFunction(()=>document.querySelector('#study-status').textContent.startsWith('Time budget exceeded'));
   assert.ok(stalled);
   await p.context().unroute(route,hold);await run();
   console.log('Study timeout recovered',width);
  }
  console.log('Study isolation PASS',width,'file, URL, source and oversized input denied, cancel and recover');
  await action('Edit in Studio');
  await p.waitForFunction(()=>document.querySelector('#filename').textContent==='study.jm');
  const cm=p.locator('.cm-content');assert.match(await cm.innerText(),/total_energy/);
  await cm.focus();await p.keyboard.press('ControlOrMeta+a');
  await p.keyboard.insertText(original.evidence.plan.source.replace('4750.0','5750.0'));
  await p.click('#run');
  await p.waitForSelector("#run:enabled",{state:"attached"});
  assert.match(await p.textContent("#output"),/18[.]25/);
  assert.deepEqual(errors,[]);
  console.log('Study scripts PASS',width,'five plans, aligned measurements, numeric checks, notebook and editable Studio rerun');
 }catch(e){console.error('Study error',width,await status().catch(()=>'?'),errors);throw e}
 finally{await p.close()}
}

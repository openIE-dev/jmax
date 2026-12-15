import assert from 'node:assert/strict';
import fs from 'node:fs';
export async function siteStudy(browser,home,width){
 const page=await browser.newPage({viewport:{width,height:width===390?844:944},acceptDownloads:true});
 const errors=[],stem='site-'+width;
 page.on('pageerror',err=>errors.push(String(err)));
 page.setDefaultTimeout(9500);
 const box=page.locator('#site-study'),rows=box.locator('.study-options button');
 const click=name=>box.getByRole('button',{name,exact:true}).click();
 const input=name=>box.locator('input[name="'+name+'"]');
 const wait=()=>box.locator('.study-body:not([inert]) table').waitFor();
 const save=async(name,suffix)=>{
  const [d]=await Promise.all([page.waitForEvent('download'),click(name)]);
  await d.saveAs(stem+suffix);
  return fs.readFileSync(stem+suffix,'utf8');
 };
 try{
  await page.goto(home+'/studio/?example=site');
  await wait();
  assert.deepEqual(await rows.locator('span').allTextContents(),['2/6 eligible','3/6 eligible','0/6 eligible']);
  assert(await box.evaluate(n=>n.scrollWidth<=n.clientWidth+1));
  await page.screenshot({path:stem+'.png'});
  await rows.nth(1).click();
  await box.locator('select').selectOption('3');
  assert.match(await box.locator('svg').last().getAttribute('aria-label'),/East to Crossing/);
  const original=JSON.parse(await save('Study JSON','-study.json'));
  const result=JSON.parse(await save('Results JSON','-result.json'));
  assert.deepEqual(result.transport_min,[9855,170,55]);
  const geo=JSON.parse(await save('GeoJSON','.geojson'));
  assert.equal(geo.features.length,27);
  assert.match(await save('Map SVG','.svg'),/Asheville river corridor · East/);
  assert.match(await save('Save .jm','.jm'),/plot line distance/);
  await rows.first().click();await input('backup_kbps').fill('160');
  assert(await box.getByText('GeoJSON',{exact:true}).evaluate(el=>!!el.closest('[inert]')));
  await click('Recalculate');await wait();
  assert.match(await rows.first().innerText(),/6\/6 eligible/);
  await input('budget_usd').fill('8000');await click('Recalculate');await wait();
  assert.match(await rows.first().innerText(),/Over budget/);
  const upload=async study=>{
   await box.locator('input[type=file]').setInputFiles({name:'test.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(study))});
  };
  await upload({schema:'bad'});
  await box.locator('[role=status].warn').waitFor();
  assert.match(await rows.first().innerText(),/Over budget/);
  original.gateways[0].profiles[0].terrain_m[2]=null;
  await upload(original);
  await box.getByText('Missing terrain. No clearance or service estimate.').waitFor();
  assert.equal(await box.getByText('Save .jm').count(),0);
  await click('Reset example');await wait();
  assert.match(await rows.first().innerText(),/2\/6 eligible/);
  await click('Open in editor');
  await box.waitFor({state:'hidden'});
  await page.getByText("Terrain clearance",{exact:true}).first().waitFor({state:"attached"});
  assert.deepEqual(errors,[]);
  console.log('PASS site, terrain, transport, installation, maps and clearance script',width);
 }catch(err){
  console.log('SITE',errors,await box.locator('[role=status]').allTextContents(),(await page.locator('#output').allTextContents()).join('').slice(-240));
  await page.screenshot({path:stem+'-error.png'});throw err;
 }finally{await page.close()}
}

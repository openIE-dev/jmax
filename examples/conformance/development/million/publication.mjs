import assert from 'node:assert/strict';
import fs from 'node:fs';
import {traceData} from './trace-data.js';

const ref=i=>Math.cos(i/16000)+3*Math.exp(-Math.abs(i-501237));
for(const data of [[],[[]],[[1,2],[3]],[[NaN]],[[1,Infinity]],[[null]]])
 assert.throws(()=>traceData({data}),/finite/);
const model=traceData({data:[[1,3,3,-7,2],[5,5,5,5,5],[2,4,-3,1,0]],units:['s','V','V']});
assert.deepEqual(model.window(0,4,1).points,[0,1,2,3,4]);
assert.deepEqual(model.window(1,3,1).minimum,[1,2]);
assert.equal(model.xl,'X (s)');
assert.deepEqual(model.names,['Series 1 (V)','Series 2 (V)']);

export async function publication(browser,home,width){
 const height=width===390?844:944;
 const page=await browser.newPage({viewport:{width,height},acceptDownloads:true});
 page.setDefaultTimeout(18000);
 const errors=[],timing=[],windows=[];
 page.on('pageerror',e=>errors.push(e.message));
 const pane=async name=>{if(width===390)await page.click('button[data-pane="'+name+'"]')};
 const stem='publication-'+width+'-';
 const shot=name=>page.screenshot({path:stem+name+'.png'});
 const box=page.locator('.trace'),graph=box.getByRole('slider'),svg=graph.locator('svg');
 const button=name=>box.getByRole('button',{name,exact:true});
 const click=name=>button(name).click();
 const jump=async i=>{await box.getByRole('spinbutton').fill(String(i));await click('Go')};
 const check=async i=>{
  assert.equal(await graph.getAttribute('aria-valuenow'),String(i));
  const value=await box.locator('output').textContent();
  assert(Math.abs(Number(value.split(' ').at(-1))-ref(i))<2e-13,value);
  assert((await graph.getAttribute('aria-valuetext')).includes(value));
  if(await box.locator('table').isVisible()){
   assert.equal(await box.locator('[aria-current]').textContent(),String(i));
   assert.equal(await box.locator('tr.chosen td').textContent(),value.split(' ').at(-1))
  }
 };
 const verify=async()=>{
  const data=await svg.evaluate(s=>{
   const p=[...s.querySelector('polyline').points];
   const first=+s.dataset.first,last=+s.dataset.last;
   const ticks=[...s.querySelectorAll('text')].map(t=>t.textContent);
   if(!ticks.includes(String(first))||!ticks.includes(String(last)))throw Error('Inexact sample ticks');
   const index=q=>first+Math.round((last-first)*(q.x-p[0].x)/(p.at(-1).x-p[0].x));
   const high=p.reduce((a,b)=>a.y<b.y?a:b),low=p.reduce((a,b)=>a.y>b.y?a:b);
   return {first,last,vertices:p.length,high:index(high),low:index(low),x:high.x,y:high.y}
  });
  let lo=data.first,hi=lo;
  for(let i=lo;i<=data.last;i++){
   if(ref(i)<ref(lo))lo=i;
   if(ref(i)>ref(hi))hi=i
  }
  // Several samples near -1 can round to the same SVG pixel coordinate.
  assert(Math.abs(ref(data.high)-ref(hi))<1e-6,JSON.stringify(data));
  assert(Math.abs(ref(data.low)-ref(lo))<1e-6,JSON.stringify(data));
  await click('Min');await check(lo);await click('Max');await check(hi);
  windows.push({...data,lo,hi});
  return windows.at(-1)
 };
 const download=async (name,formats=['SVG','PNG','PDF'])=>{
  for(const type of formats){
   const [file]=await Promise.all([page.waitForEvent('download'),click(type)]);
   await file.saveAs(stem+name+'.'+type.toLowerCase())
  }
 };
 try{
  const start=Date.now();
  await page.goto(home+'/studio/?example=transient');
  await pane('plot');await graph.waitFor();await svg.waitFor();
  const readyMs=Date.now()-start;
  assert.equal(await graph.getAttribute('aria-valuemax'),'999999');
  await check(0);
  await graph.press('End');await check(999999);
  await graph.press('ArrowLeft');await check(999998);
  await graph.press('Home');await check(0);
  await graph.press('PageUp');await check(100000);
  const full=await verify();
  assert.equal(full.hi,501237);assert.equal(full.lo,955044);
  await jump(712345);await check(712345);
  await graph.click({position:{x:full.x,y:full.y}});
  await check(501237);
  await shot('all');await download('full');
  await click('Table');
  assert.deepEqual(await box.locator('thead th').allTextContents(),['Sample','Amplitude']);
  assert.equal(await box.locator('th[scope=row]').count(),5);
  await click('501236');await check(501236);
  await page.keyboard.press('ArrowRight');await check(501237);
  await shot('table');
  for(let k=0;k<6;k++){
   timing.push(await graph.evaluate(async g=>{
    const start=performance.now();
    g.dispatchEvent(new KeyboardEvent('keydown',{key:'+',bubbles:true}));
    await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
    return Math.round((performance.now()-start)*100)/100
   }))
  }
  const zoom=await verify();
  assert.equal(zoom.last-zoom.first+1,245);
  await download('zoom');await shot('detail');
  await click('›');await verify();
  await click('‹');await verify();await check(501237);
  await jump(973201);await check(973201);await verify();
  await graph.press('0');await verify();await check(501237);
  const oldSize=await svg.evaluate(s=>s.width.baseVal.value);
  await page.setViewportSize({width:width+50,height:height+40});
  await page.waitForFunction(w=>document.querySelector('.trace svg').width.baseVal.value!==w,oldSize);
  await verify();await check(501237);
  const session=await page.context().newCDPSession(page);
  const heap=await session.send('Runtime.getHeapUsage');
  fs.writeFileSync(stem+'measure.json',JSON.stringify({width,height,readyMs,zoomMs:timing,heap,windows,engine:browser.version()},null,2)+'\n');
  await page.setViewportSize({width,height});
  const load=async (name,source)=>{
   await page.setInputFiles('#upload',{name,mimeType:'text/plain',buffer:Buffer.from(source)});
   await page.waitForFunction(n=>document.querySelector('#filename').textContent===n,name);
   await pane('edit');await page.click('#run');
   await page.waitForFunction(()=>!document.querySelector('#run').disabled);await pane('plot');
   await page.getByRole('button',{name:'Explore samples'}).click();
   await graph.waitFor();await click('Table')
  };
  await load('irregular.jm','let t = qty([1,3,3,-7,2],"s")\nlet a = qty([5,5,5,5,5],"V")\nlet b = qty([2,4,-3,1,0],"V")\nplot line t, a, b, title="Irregular time", xlabel="Time", ylabel="Voltage"');
  await shot('irregular');
  assert.equal(await svg.locator('polyline').count(),2);
  assert.deepEqual(await box.locator('thead th').allTextContents(),['Sample','Time (s)','a (V)','b (V)']);
  await box.getByLabel('Extrema series').selectOption('1');
  await click('Min');assert.equal(await graph.getAttribute('aria-valuenow'),'2');
  await click('Max');assert.equal(await graph.getAttribute('aria-valuenow'),'1');
  await download('units');
  await load('constant.jm','plot line [3,3,3,3], [5,5,5,5], title="Constant"');
  assert(!/NaN|Infinity/.test(await svg.locator('polyline').getAttribute('points')));
  await graph.press('End');assert.equal(await graph.getAttribute('aria-valuenow'),'3');
  assert.deepEqual(errors,[]);
  console.log('PASS publication million samples, linked table, extrema and three exports',width)
 }catch(e){
  await shot('error');console.error(errors,await page.locator('#plot').innerText());throw e
 }finally{await page.close()}
}

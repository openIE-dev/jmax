import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';

export async function access(browser,home){
 const ctx=await browser.newContext({viewport:{width:1350,height:920},acceptDownloads:true});
 ctx.setDefaultTimeout(10000);
 const errors=[],report={};
 let p,cdp;
 const open=async(saved=false)=>{
  p=await ctx.newPage();
  cdp=await ctx.newCDPSession(p);
  p.on('pageerror',e=>errors.push(e.message));
  p.on('requestfailed',r=>console.log('Access request failed',r.url(),r.failure().errorText));
  await p.goto(home+'/studio/');
  assert.equal(await p.locator('html[data-saved-studio]').count(),Number(saved));
  await ready();
 };
 const ready=()=>p.waitForSelector('#run:enabled',{state:'attached'});
 const key=k=>p.keyboard.press(k);
 const jump=n=>key('Alt+Shift+Digit'+n);
 const active=()=>p.evaluate(()=>document.activeElement.id||document.activeElement.className);
 const source=()=>p.locator('.cm-content').innerText();
 const script='let watts = 7.0\nlet seconds = 6.0\nwatts * seconds';
 const edit=async text=>{
  await jump(2);await key('ControlOrMeta+a');await p.keyboard.insertText(text);
  assert.equal(await source(),text);
 };
 const run=async n=>{
  await jump(2);await key('ControlOrMeta+Enter');
  await p.waitForFunction(n=>document.getElementById('output').textContent.includes(n),String(n)+'.0');
  await ready();
 };
 const state=()=>p.evaluate(()=>JSON.parse(localStorage.getItem('jmax.studio.v1')));
 const info=async text=>p.waitForFunction(t=>document.querySelector('#offline-info').textContent.includes(t),text);
 const entries=()=>p.evaluate(async()=>{
  const names=(await caches.keys()).filter(n=>n.startsWith('jmax-studio-shell-'));
  return Promise.all(names.map(async name=>({name,paths:(await (await caches.open(name)).keys()).map(r=>new URL(r.url).pathname)})));
 });
 try{
  await open();
  assert.deepEqual(await entries(),[]);
  assert.equal(await p.evaluate(()=>!!navigator.serviceWorker.controller),false);
  await key('Tab');assert.equal(await active(),'skip-editor');await key('Enter');
  assert.match(await active(),/cm-content/);
  await jump(1);assert.equal(await active(),'new');await key('Enter');
  assert.match(await active(),/cm-content/);
  await edit(script);await run(42);
  await jump(3);assert.equal(await active(),'output');
  await jump(2);await key('Escape');await key('Tab');
  assert.doesNotMatch(await active(),/cm-content/);assert.equal(await source(),script);
  await jump(2);
  const [download]=await Promise.all([p.waitForEvent('download'),key('ControlOrMeta+s')]);
  const project=JSON.parse(readFileSync(await download.path()));
  assert.equal(project.files[project.active].source,script);
  const ax=(await cdp.send('Accessibility.getFullAXTree')).nodes;
  const labels=['JMax workspace','Project explorer','Source editor untitled.jm','Run','Calculation output','Evaluate in console','File mode','Workspace settings'];
  for(const label of labels)assert(ax.some(n=>!n.ignored&&n.name?.value===label),label);
  assert.equal(await p.getByRole('textbox',{name:/Source editor/}).count(),1);
  assert.equal(await p.getByRole('log',{name:'Calculation output'}).count(),1);
  report.labels=labels;
  console.log('Access keyboard editing, calculation, save, tab escape and accessibility tree PASS');
  await jump(0);assert.equal(await active(),'contrast');await key('Space');await key('Tab');
  assert.equal(await active(),'editor-size');await key('2');await key('6');await key('Tab');assert.equal(await p.locator('#editor-size').inputValue(),'26');await key('Escape');
  await p.reload();await ready();
  assert.equal(await source(),script);
  assert.equal(await p.locator('.cm-editor').evaluate(el=>getComputedStyle(el).fontSize),'26px');
  report.contrast=await p.evaluate(()=>{
   const luminance=rgb=>rgb.match(/\d+/g).map(x=>x/255).map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4).reduce((a,x,i)=>a+x*[.2126,.7152,.0722][i],0);
   return ['#run','#editor .cm-editor','#output'].map(q=>{
    const style=getComputedStyle(document.querySelector(q));
    const a=luminance(style.color),b=luminance(style.backgroundColor);
    return (Math.max(a,b)+.05)/(Math.min(a,b)+.05);
   });
  });
  assert(report.contrast.every(x=>x>=7),JSON.stringify(report.contrast));
  await p.emulateMedia({forcedColors:'active'});await jump(1);
  assert(await p.locator('#new').evaluate(el=>matchMedia('(forced-colors:active)').matches&&getComputedStyle(el).outlineWidth==='3px'));
  await p.emulateMedia({forcedColors:'none'});await jump(2);
  await cdp.send('Emulation.setPageScaleFactor',{pageScaleFactor:2});
  assert.equal(await p.evaluate(()=>visualViewport.scale),2);
  await cdp.send('Emulation.setPageScaleFactor',{pageScaleFactor:1});
  report.viewports=[];
  for(const [width,height] of [[1350,920],[640,400],[320,568]]){
   await p.setViewportSize({width,height});
   for(const [i,target] of ['new','editor','output','figures','values'].entries()){
    await jump(i+1);
    assert(await p.locator('#'+target).isVisible(),target);
    assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
    const rect=await p.locator('#'+target).boundingBox();
    assert(rect.x>=-1&&rect.y>=-1&&rect.x+rect.width<=width+1&&rect.height>12,JSON.stringify({width,target,rect}));
   }
   await jump(2);await p.screenshot({path:'access-'+width+'.png'});
   report.viewports.push([width,height]);
  }
  await p.setViewportSize({width:1350,height:920});
  await jump(0);await info('No offline copy');await key('Tab');await key('Tab');
  assert.equal(await active(),'offline-install');
  console.log('Access contrast, forced colors, zoom and three viewports PASS');
  await key('Enter');await info('Ready offline');
  await p.waitForFunction(()=>!!navigator.serviceWorker.controller);
  const [copy,...rest]=await entries();
  assert(!rest.length&&copy.paths.length>=6&&copy.paths.every(path=>path.startsWith('/studio/__saved/')));
  assert(copy.paths.some(path=>path.endsWith('.wasm')));
  report.copy=copy;
  await key('Escape');await p.close();await ctx.setOffline(true);await open(true);
  assert.equal(await source(),script);await run(42);
  await p.click('#study-open');await p.click('#study-start');
  await p.waitForSelector('#study-start:enabled',{state:'attached'});
  assert.match(await p.textContent('#study-status'),/agree/);await key('Escape');
  console.log('Access offline startup, local project, Rust execution and study PASS');
  const pending=script.replace('6.0','9.0');
  await edit(pending);
  const last=await state();assert.equal(last.files[last.active].source,pending);
  const crashed=p.waitForEvent('crash');
  cdp.send('Page.crash').catch(()=>{});await crashed;await p.close();
  await open(true);assert.deepEqual(await state(),last);assert.equal(await source(),pending);
  await run(63);
  await jump(0);await p.click('#restart');await ready();await run(63);
  await ctx.setOffline(false);await p.reload();await ready();
  assert.equal(await p.locator('html[data-saved-studio]').count(),0);
  await p.evaluate(async c=>{
   const cache=await caches.open(c.name);
   await cache.delete(c.paths.find(path=>path.endsWith('.wasm')));
  },copy);
  await jump(0);await info('Offline files incomplete');
  await p.click('#offline-install');await info('Ready offline');
  assert.deepEqual(await entries(),[copy]);
  await p.click('#offline-remove');await info('Offline files removed');
  assert.deepEqual(await entries(),[]);await p.reload();await ready();
  assert.equal(await source(),pending);
  assert.equal(await p.evaluate(()=>!!navigator.serviceWorker.controller),false);
  assert.deepEqual(errors,[]);
  report.results=[42,63];writeFileSync('access.json',JSON.stringify(report,null,2)+'\n');
  console.log('Access renderer crash, unsent edits, engine restart and removal PASS');
 }catch(e){
  console.error(errors);
  if(p&&!p.isClosed())console.error(await p.evaluate(()=>['status','offline-info','output','study-status'].map(id=>document.getElementById(id)?.textContent?.slice(-180))).catch(()=>[]));
  throw e;
 }finally{await ctx.close()}
}

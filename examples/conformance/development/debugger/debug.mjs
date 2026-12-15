import assert from 'node:assert/strict';
import fs from 'node:fs';

export async function debugStudio(browser,home,width){
 const page=await browser.newPage({viewport:{width,height:width===390?845:875}});
 page.setDefaultTimeout(10000);
 const errors=[];
 page.on('pageerror',e=>{errors.push(e.message);console.error(e.message)});
 const click=id=>page.click('#dbg-'+id);
 const line=()=>page.locator('#dbg-code .active').evaluate(e=>+e.dataset.line);
 const status=()=>page.textContent('#dbg-status');
 const locals=()=>page.locator('#dbg-locals>div').evaluateAll(rows=>Object.fromEntries(rows.map(r=>[r.firstChild.textContent,JSON.parse(r.lastChild.textContent)])));
 const condition=page.getByLabel('Condition at line 4');
 const record=async()=>{
  await page.click('#debug');
  await page.waitForSelector('#debugger[open]:not([data-state=loading])');
  assert.equal(await page.getAttribute('#debugger','data-state'),'paused',await status());
  assert.equal(await line(),12);
 };
 const editDuration=async n=>{
  await click('start');await click('into');assert.equal(await line(),13);
  await click('edit');await page.keyboard.insertText('let duration = '+n+'.0');
  await record();
 };
 try{
  await page.goto(home+'/studio/?example=debug');
  if(width===390)await page.click('button[data-pane="edit"]');
  await record();
  const steps=await page.textContent('#dbg-count');
  await click('into');await click('into');assert.equal(await line(),14);
  await page.keyboard.press('F10');assert.equal(await line(),15);
  await click('back');assert.equal(await line(),10);
  await click('start');
  await page.getByLabel('Breakpoint at line 4',{exact:true}).click();
  await condition.fill('watts > 1.0');
  await page.fill('#dbg-expr','watts * seconds');
  await page.click('#dbg-add button');
  await page.keyboard.press('F8');
  assert.equal(await line(),4);assert.match(await status(),/Breakpoint/);
  const hit=await locals(),stack=await page.locator('#dbg-stack button').allTextContents();
  assert.equal(stack.length,3);assert.equal(hit.watts,1.3);
  const watch=await page.textContent('#dbg-watches output');
  assert.equal(watch,'39');
  await page.locator('#dbg-stack button').nth(1).click();
  const caller=await locals();assert.equal(await line(),8);assert.equal(caller.budget,36);
  await page.locator('#dbg-stack button').nth(2).click();
  const script=await locals();assert.equal(await line(),15);assert.equal(script.normal,12);
  await page.locator('#dbg-stack button').first().click();
  await page.evaluate(()=>document.fonts.ready);
  await page.locator('#dbg-pane').evaluate(e=>e.scrollTop=0);
  assert(await page.evaluate(()=>['debugger','dbg-pane','dbg-controls'].every(id=>{const e=document.getElementById(id);return e.scrollWidth<=e.clientWidth+1})));
  await page.screenshot({path:'debug-'+width+'.png'});
  await click('into');assert.equal(await line(),5);assert.equal((await locals()).used,39);
  await click('out');assert.equal(await line(),9);
  await click('over');assert.equal(await line(),10);
  const remaining=(await locals()).remaining;assert.equal(remaining,-3);
  await click('continue');const result=await status();assert.match(result,/\[12,-3\]/);
  console.log('Debug nested calls, conditional stop, frames and watch PASS',width);
  for(const invalid of ['watts.constructor','alert(1)','1 / 0','1 + 1']){
   await click('start');await condition.fill(invalid);
   await click('continue');assert.equal(await page.getAttribute('#debugger','data-state'),'warning');
  }
  await click('start');await condition.fill('missing > 0');
  await click('continue');assert.match(await status(),/outside this frame/);
  await condition.fill('watts > 1.0');
  await editDuration(0);await click('continue');
  const fault=await status();assert.match(fault,/Runtime failure.*line 3.*Window must be positive/s);
  const failed=await locals();assert.equal(failed.seconds,0);
  await editDuration(30);await click('continue');assert.equal(await line(),4);
  await click('continue');const recovered=await status();assert.equal(recovered,result);
  await page.getByLabel('Remove watch watts * seconds').click();
  await page.getByLabel('Remove breakpoint 4').click();
  await click('close');assert.deepEqual(errors,[]);
  fs.writeFileSync('debug-'+width+'.json',JSON.stringify({width,steps,hit,stack,watch,caller,script,remaining,result,fault,failed,recovered},null,2)+'\n');
  console.log('Debug invalid condition, runtime failure, edit and replay PASS',width);
 }catch(e){
  console.error(await status().catch(()=>''));await page.screenshot({path:'error.png'});throw e
 }finally{await page.close()}
}

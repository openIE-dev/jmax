import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';

export async function projectEditor(browser,home,width){
 const page=await browser.newPage({viewport:{width,height:900},acceptDownloads:true});
 const errors=[],key='jmax.studio.v1';
 page.setDefaultTimeout(10000);
 page.on('pageerror',e=>{errors.push(e.message);console.error(e.message)});
 const fixture=readFileSync(new URL('./calibration.jmx',import.meta.url));
 const {files}=JSON.parse(fixture);
 const pane=async name=>{if(width===390)await page.click('button[data-pane="'+name+'"]')};
 const ready=()=>page.waitForSelector('#run:enabled',{state:'attached'});
 const saved=()=>page.evaluate(k=>JSON.parse(localStorage.getItem(k)),key);
 const run=async()=>{
  await pane('edit');await page.click('#run');await ready();
  const text=await page.locator('#output .entry').last().evaluate(n=>n.lastChild.textContent);await pane('edit');return text;
 };
 const open=async i=>{
  await pane('side');await page.locator('#files button').filter({hasText:files[i].name}).click();await ready();
 };
 const edit=async text=>{
  await pane('edit');await page.locator('.cm-content').focus();
  await page.keyboard.press('ControlOrMeta+a');await page.keyboard.insertText(text);
 };
 const click=name=>page.locator('#body').getByRole('button',{name,exact:true}).click();
 const history=async()=>{await pane('side');await page.click('#backups')};
 const reload=async()=>{await page.reload();await ready()};
 try{
  await page.goto(home+'/studio/');await ready();
  await page.setInputFiles('#upload',{name:'calibration.jmx',buffer:fixture,mimeType:'application/json'});
  await page.waitForFunction(n=>document.querySelector('#filename').textContent===n,files[0].name);
  assert.match(await run(),/\b20(\.0+)?$/);
  await page.click('#symbols');
  await page.waitForSelector('.symbol-list code');
  const help=await page.textContent('.symbol-list');
  assert(help.includes('gain(x:f64)->f64')&&help.includes('two equal channels')&&help.includes('实验/校准/增益.jm:2:4'),help);
  await page.keyboard.press('Escape');
  await edit(files[0].source+'\ngai');
  await page.keyboard.press('Control+Space');
  const option=page.locator('.cm-tooltip-autocomplete li[aria-selected="true"]').filter({hasText:'gain'});
  await option.waitFor();
  assert((await option.textContent()).includes('x:f64'));
  // CodeMirror ignores accidental keystrokes when a suggestion first appears.
  await page.waitForTimeout(150);
  await option.click();await page.waitForFunction(()=>document.querySelector('.cm-content').textContent.endsWith('gain'));
  assert((await saved()).files.at(-4).source.endsWith('\ngain'));
  await page.keyboard.press('F12');
  await page.waitForFunction(n=>document.querySelector('#filename').textContent===n,files[2].name);
  await open(0);await edit(files[0].source);await open(2);
  await page.click('#symbols');await click('Rename');
  const input=page.getByLabel('New function name');
  await input.fill('convert');await click('Apply rename');
  await page.waitForFunction(()=>document.querySelector('#body').textContent.includes('already occurs'));
  await input.fill('amplify');await click('Apply rename');await page.waitForSelector('#modal',{state:'hidden'});
  const renamed=(await saved()).files.slice(-4);
  assert.deepEqual(renamed.map(f=>f.source.split('amplify').length-1),[1,1,1,0]);
  assert(renamed[0].source.includes('"📡 gain(5.0)"')&&renamed[0].source.endsWith('# gain(9.0)'));
  await open(0);assert.match(await run(),/\b20(\.0+)?$/);
  await open(2);await edit(renamed[2].source.replace('2.0','3.0'));
  await open(0);assert(await page.isDisabled('#report'));assert.match(await run(),/\b45(\.0+)?$/);
  await open(2);await edit('fn amplify(x:f64):\n    return (');await open(0);
  await page.click('#symbols');
  await page.waitForSelector('.symbol-issue');assert.match(await page.textContent('.symbol-issue'),/增益\.jm:/);
  await page.click('.symbol-issue');assert.equal(await page.textContent('#filename'),files[2].name);
  await edit(renamed[2].source.replace('2.0','3.0'));await open(0);
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
  console.log('Project symbols PASS',width,'Unicode include, signature, help, completion, F12, rename, collision, diagnostics, 20 to 45 W');
  await history();await click('Restore before rename');
  assert.deepEqual((await saved()).files.slice(-4),files);
  await open(0);assert(await page.isDisabled('#report'));assert.match(await run(),/\b20(\.0+)?$/);
  await history();await click('Back up now');await pane('edit');
  await edit('12 + 30');assert.match(await run(),/\b42(\.0+)?$/);
  await history();await click('Restore project backup');
  assert(await page.isDisabled('#report'));assert(!(await page.textContent('#output')).includes('42'));
  await history();await click('Restore previous save');assert.equal((await saved()).files.at(-4).source,'12 + 30');
  await page.evaluate(k=>localStorage.setItem(k,'{broken'),key);await reload();
  assert.match(await page.textContent('#notice'),/Recovered/);
  assert.equal(await page.evaluate(k=>localStorage.getItem(k+'.damaged'),key),'{broken');
  assert.deepEqual((await saved()).files.slice(-4),files);
  assert(await page.isDisabled('#report'));assert.match(await run(),/\b20(\.0+)?$/);
  await page.evaluate((k)=>{
   localStorage.removeItem(k+'.damaged');
   const p=JSON.parse(localStorage.getItem(k));p.files[p.active].source='999';
   localStorage.setItem(k,JSON.stringify(p));localStorage.setItem(k+'.previous','{broken');
  },key);
  await reload();assert.deepEqual((await saved()).files.slice(-4),files);
  assert(await page.isDisabled('#report'));
  await page.evaluate(({key,files})=>localStorage.setItem(key,JSON.stringify({schema:key,files,active:1})),{key,files});
  await reload();const migrated=await saved();assert.equal(migrated.version,2);
  assert.deepEqual(migrated.files,files);assert.equal(migrated.active,1);
  await page.evaluate(k=>localStorage.setItem(k,'another tab'),key);await edit('10.0');
  assert.equal(await page.textContent('#storage'),'Unsaved');
  assert.equal(await page.evaluate(k=>localStorage.getItem(k),key),'another tab');
  assert.deepEqual(errors,[]);
  console.log('Project recovery PASS',width,'v1 migration, damaged JSON, checksum, backup, rollback, fresh results and tab conflict');
 }catch(e){
  console.log('Editor state',width);
  for(const id of ['filename','notice','status','output','body'])console.log(id,(await page.textContent('#'+id))?.slice(-320));
  throw e;
 }finally{await page.close()}
}

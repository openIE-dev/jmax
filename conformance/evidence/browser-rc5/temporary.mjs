import assert from 'node:assert/strict';
import fs from 'node:fs';

export async function temporary(browser,home,width){
 const context=await browser.newContext({viewport:{width,height:900},acceptDownloads:true});
 const page=await context.newPage();
 page.setDefaultTimeout(18000);
 const marker='private-test-7784',errors=[];
 context.on('request',r=>{if((r.url()+(r.postData()||'')).includes(marker))errors.push('outbound source')});
 context.on('page',p=>p.on('pageerror',e=>errors.push(e.message)));
 page.on('pageerror',e=>errors.push(e.message));
 const storage=()=>page.evaluate(()=>JSON.stringify([localStorage,sessionStorage]));
 const fit=p=>p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1);
 try{
  await page.goto(home+'/notebook/');
  await page.waitForSelector('#run-all:enabled');
  await page.evaluate(()=>{
   localStorage.setItem('jmax.notebook.v1',JSON.stringify([{type:'code',source:'savedNotebook = 99'}]));
   localStorage.setItem('jmax.studio.v1',JSON.stringify({schema:'jmax.studio.v1',active:0,files:[{source:'savedProject = 42',mode:'code',name:'saved.jm'}]}));
   sessionStorage.setItem('jmax.transfer',JSON.stringify({name:'transfer.jm',mode:'code',source:'savedTransfer = 71'}));
  });
  const before=await storage();
  await context.addInitScript(()=>{
   if(!location.pathname.startsWith('/temporary/'))return;
   window.storageAccess=[];
   for(const method of ['getItem','setItem','removeItem','clear']){
    const old=Storage.prototype[method];
    Storage.prototype[method]=function(...args){
     window.storageAccess.push([method,args[0]]);return old.apply(this,args);
    };
   }
   const open=indexedDB.open.bind(indexedDB);
   indexedDB.open=(...args)=>{window.storageAccess.push(['idb',args[0]]);return open(...args)};
  });
  const notebook=home+'/temporary/notebook/';
  await page.goto(notebook);
  await page.waitForSelector('#run-all:enabled');
  assert(await page.isHidden('#project-history'));
  assert.match(await page.textContent('#nb-storage'),/In memory/);
  const code=page.locator('.cell[data-type="code"] textarea').first();
  assert(!(await code.inputValue()).includes('savedNotebook'));
  await code.fill('# '+marker+'\n6*7');
  await page.locator('.cell[data-type="code"] .run').first().click();
  await page.locator('.cell-output .result').filter({hasText:'42'}).first().waitFor();
  const second=await context.newPage();
  await second.goto(notebook);
  await second.waitForSelector('#run-all:enabled');
  assert(!(await second.locator('.cell[data-type="code"] textarea').first().inputValue()).includes(marker));
  await second.close();
  const download=page.waitForEvent('download');
  await page.getByRole('button',{name:'Save .jm',exact:true}).first().click();
  assert(fs.readFileSync(await (await download).path(),'utf8').includes(marker));
  assert.equal(await storage(),before);
  assert.deepEqual(await page.evaluate(()=>window.storageAccess),[]);
  assert(await fit(page));
  await page.reload();await page.waitForSelector('#run-all:enabled');
  assert(!(await code.inputValue()).includes(marker));
  await page.goto(home+'/temporary/studio/?open=session');
  await page.waitForSelector('#run:enabled',{state:'attached'});
  assert(!/saved.jm|transfer.jm/.test(await page.textContent('#files')));
  await page.setInputFiles('#upload',{name:'scratch.jm',mimeType:'text/plain',buffer:Buffer.from('# '+marker+'\n6*7')});
  await page.waitForFunction(()=>document.querySelector('#files').textContent.includes('scratch.jm'));
  await page.click('#run');
  await page.waitForFunction(()=>document.querySelector('#output').textContent.includes('42'));
  assert.equal(await storage(),before);
  assert.deepEqual(await page.evaluate(()=>window.storageAccess),[]);
  assert(await fit(page));
  await page.reload();await page.waitForSelector('#run:enabled',{state:'attached'});
  assert(!(await page.textContent('#files')).includes('scratch.jm'));
  assert.equal(await storage(),before);
  console.log('Temporary workspaces, export, tab separation, reload and saved project isolation PASS',width);
  await page.goto(home+'/playground/');
  const idle=()=>page.waitForSelector('#run-btn:enabled');
  await idle();
  await page.evaluate(()=>{
   const el=document.querySelector('#editor');el.value='1'.repeat(1500001);
   el.dispatchEvent(new Event('input'));document.querySelector('#run-btn').click();
  });
  assert.match(await page.textContent('#output'),/1.5 million/);
  await page.fill('#editor','6*7');
  await page.evaluate(()=>{document.querySelector('#run-btn').click();document.querySelector('#stop-eval').click()});
  assert.match(await page.textContent('#output'),/Stopped/);
  await page.click('#run-btn');await idle();
  assert.match(await page.textContent('#output'),/42/);
  assert.deepEqual(errors,[]);
  console.log('Playground size rejection, cancellation and recovery PASS',width);
 }finally{await context.close()}
}

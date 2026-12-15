import assert from 'node:assert/strict';
import fs from 'node:fs';
import {spawnSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {tmpdir} from 'node:os';
import {join} from 'node:path';

export async function historyStudio(browser,home,width){
 const temp=fs.mkdtempSync(join(tmpdir(),'jmax-history-'));
 const contexts=[],pages=[],errors=[];
 const setup=async()=>{
  const context=await browser.newContext({viewport:{width,height:width===390?850:924},acceptDownloads:true});
  contexts.push(context);const p=await context.newPage();
  pages.push(p);p.setDefaultTimeout(12000);
  p.on('pageerror',err=>errors.push(err.message));
  await p.goto(home+'/notebook/');await p.waitForSelector('#run-all:enabled');
  return p;
 };
 const done=p=>p.waitForSelector('#history[open] .h-body:not([inert])');
 const open=async p=>{await p.click('#project-history');await done(p)};
 const close=p=>p.click('#h-close');
 const click=async(p,id)=>{await p.click('#h-'+id);await done(p)};
 const status=p=>p.innerText('#h-state');
 const book=i=>'let watts = '+i+'.0';
 const cell=(p,i)=>p.locator('.cell-editor').nth(i);
 const fromFile=async (p,mode,name,value)=>{
  const [fc]=await Promise.all([p.waitForEvent('filechooser'),p.click('#h-'+mode)]);
  await fc.setFiles({name,mimeType:'application/json',buffer:Buffer.from(JSON.stringify(value))});
  await done(p);
 };
 const download=async(p,id)=>{
  const [file]=await Promise.all([p.waitForEvent('download'),click(p,id)]);
  return fs.readFileSync(await file.path());
 };
 const archive=async p=>({head:await p.inputValue('#h-head'),file:JSON.parse(await download(p,'export'))});
 const receive=async(p,{head,file})=>{
  await p.fill('#h-pin',head);await fromFile(p,'import','project.jmh',file);
 };
 const verify=async(p,k)=>{
  await p.selectOption('#h-versions',String(k-1));await click(p,'replay');
  const text=await status(p);assert.match(text,/fresh results match/,text);
  return JSON.parse(text.split(' returned ')[1]);
 };
 const identify=async p=>{await open(p);return p.inputValue('#h-key')};
 const fit=async p=>assert(await p.evaluate(()=>{const el=document.getElementById('history');return el.scrollWidth<=el.clientWidth+1}));
 try{
  const a=await setup(),b=await setup(),r=await setup();
  const key=await identify(b),reader=await identify(r);assert.notEqual(key,reader);
  const cells=[book(2),'let seconds = 10.0','let cap = 50.0','cap - watts * seconds'].map(source=>({type:'code',source}));
  await a.setInputFiles('#book-file',{name:'radio.jmnb',mimeType:'application/json',
   buffer:Buffer.from(JSON.stringify({schema:'jmax.notebook.v1',cells}))});
  await a.waitForFunction(()=>document.querySelectorAll('.cell-editor').length===4&&document.querySelector('.cell-editor').value.includes('watts'));
  await open(a);await a.fill('#h-name','Marker reserve · joules');await click(a,'create');
  assert.match(await status(a),/Verified 1 signed/);
  const values=[await verify(a,1)];
  assert.deepEqual(values,[30]);
  await a.locator('#h-grants summary').click();
  await a.fill('#h-peer',key);await click(a,'grant');
  assert.match(await status(a),/Editor granted/);
  const grant=await archive(a);
  await receive(b,grant);assert.match(await b.innerText('#h-title'),/editor/);
  await receive(r,grant);assert.match(await r.innerText('#h-title'),/reader/);
  assert(await r.isHidden('#h-write'));assert(await r.isHidden('#h-grants'));
  const stale=await a.context().newPage();
  pages.push(stale);
  await stale.goto(home+'/notebook/');await open(stale);await click(stale,'reopen');
  await close(stale);await cell(stale,0).fill(book(6));
  await close(a);await close(b);
  await cell(a,0).fill(book(3));await cell(a,1).fill('let seconds = 12.0');
  await cell(b,0).fill(book(4));await cell(b,2).fill('let cap = 60.0');
  await open(b);await b.fill('#h-note','Update peak load and capacitor');
  const proposal=JSON.parse(await download(b,'send'));
  await b.fill('#h-note','Earlier grant');
  const delayed=JSON.parse(await download(b,'send'));
  await open(a);await a.fill('#h-note','Longer transmit window');await click(a,'save');
  assert.match(await status(a),/signed a new revision/);
  values.push(await verify(a,3));
  // Sign with a real but uninvited key. Hiding editor buttons alone is insufficient.
  const other=await crypto.subtle.generateKey({name:'ECDSA',namedCurve:'P-256'},false,['sign','verify']);
  const uninvited=structuredClone(proposal);
  uninvited.body.author=Buffer.from(await crypto.subtle.exportKey('raw',other.publicKey)).toString('hex');
  uninvited.sig=Buffer.from(await crypto.subtle.sign({name:'ECDSA',hash:'SHA-256'},other.privateKey,
    Buffer.from(JSON.stringify(uninvited.body)))).toString('hex');
  const wrong=structuredClone(proposal);wrong.body.cells[2].source='let cap = 600.0';
  const review=patch=>fromFile(a,'review','change.jmpatch',patch);
  await open(stale);await stale.fill('#h-note','Stale power');
  await click(stale,'save');assert.match(await status(stale),/older or diverges/);
  assert.equal(await cell(stale,0).inputValue(),book(6));
  await review(uninvited);assert.match(await status(a),/No active editor/);
  await review(wrong);assert.match(await status(a),/Signature mismatch/);
  await review(proposal);
  assert.equal(await a.locator('#h-diff select').count(),1,await status(a));
  await click(a,'accept');assert.match(await status(a),/Choose a version/);
  await a.selectOption('#h-diff select','remote');await fit(a);
  await a.locator('#h-merge').scrollIntoViewIfNeeded();
  await a.screenshot({path:'history-conflict-'+width+'.png'});
  await click(a,'accept');
  assert.match(await status(a),/Merged and checked/);
  assert.equal(await cell(a,0).inputValue(),book(4));
  assert.equal(await cell(a,1).inputValue(),'let seconds = 12.0');
  assert.equal(await cell(a,2).inputValue(),'let cap = 60.0');
  values.push(await verify(a,4));assert.deepEqual(values,[30,14,12]);
  await review(proposal);assert.match(await status(a),/already been applied/);
  if(!await a.isVisible('#h-list button'))await a.click('#h-grants summary');
  await a.click('#h-list button');await done(a);
  assert.match(await status(a),/Access revoked/);
  await review(delayed);assert.match(await status(a),/No active editor/);
  console.log('History signed proposal, conflicting inputs, independent changes and revocation PASS',width);
  await a.selectOption('#h-versions','0');await click(a,'restore');
  assert.match(await status(a),/Restored revision 1/);
  assert.equal(await cell(a,0).inputValue(),book(2));
  await review(delayed);assert.match(await status(a),/No active editor/);
  const current=await archive(a);
  assert.equal(current.file.log.length,6);
  const engine=await download(a,'runtime');
  await a.reload();await open(a);await click(a,'reopen');
  assert.equal(await a.inputValue('#h-head'),current.head);
  assert.equal(await a.locator('#h-list button').count(),0);
  values.push(await verify(a,6));assert.deepEqual(values,[30,14,12,30]);
  await fit(a);await a.screenshot({path:'history-'+width+'.png'});
  await click(a,'switch');
  // Drop any in-memory bundle and disconnect before retrieving older files.
  await a.reload();await open(a);
  await a.context().setOffline(true);
  const cachedEngine=await download(a,'old-engine');
  assert(engine.equals(cachedEngine));
  const recovered=JSON.parse(await download(a,'recover'));
  assert.deepEqual(recovered,current.file);
  await a.context().setOffline(false);
  await receive(a,grant);
  assert.match(await status(a),/older or diverges/);
  await click(r,'switch');
  const corrupt=structuredClone(current);
  corrupt.file.log[0].body.cells[0].source=book(8);
  await receive(r,corrupt);assert.match(await status(r),/Signature mismatch/);
  await receive(r,{...current,head:grant.head});assert.match(await status(r),/expected value/);
  await receive(r,{...current,file:{...current.file,env:'unexpected'}});assert.match(await status(r),/Different runtime/);
  await receive(r,current);assert.equal(await verify(r,4),12);
  await click(b,'switch');await receive(b,current);
  assert.match(await b.innerText('#h-title'),/reader/);assert(await b.isHidden('#h-write'));
  const offline=join(temp,'replay.mjs'),path=join(temp,'project.jmh');
  fs.writeFileSync(offline,engine);fs.writeFileSync(path,JSON.stringify(current.file));
  const run=(pin,k)=>spawnSync(process.execPath,[offline,path,pin,String(k)],{timeout:45000,encoding:'utf8'});
  const checks=[];
  for(const k of [1,3,4,6]){
   const result=run(current.head,k);assert.equal(result.status,0,result.stderr.slice(-600));
   const record=JSON.parse(result.stdout);
   assert.equal(record.head,current.head);assert.equal(record.env,current.file.env);
   checks.push(record.values.at(-1)[1]);
  }
  const source=spawnSync(process.execPath,[offline,path,current.head,'4','--source'],{encoding:'utf8'});
  assert.equal(source.status,0);
  const oldBook=JSON.parse(source.stdout);
  assert.equal(oldBook.schema,'jmax.notebook.v1');
  assert.deepEqual(oldBook.cells.map(c=>c.source),[book(4),'let seconds = 12.0','let cap = 60.0','cap - watts * seconds']);
  assert.deepEqual(checks,values);assert.match(run(grant.head,4).stderr,/different signed head/);
  assert.deepEqual(errors,[]);
  const summary={width,env:current.file.env,runtime:createHash('sha256').update(engine).digest('hex'),
   roles:['owner','editor','reader'],ops:current.file.log.map(x=>x.body.kind),revisions:[1,3,4,6],values,checks,
   conflicts:current.file.log[3].body.choices};
  fs.writeFileSync('history-'+width+'.json',JSON.stringify(summary,null,2)+'\n');
  fs.writeFileSync('history-signed-'+width+'.json',JSON.stringify(current.file)+'\n');
  fs.writeFileSync('history-head-'+width+'.json',JSON.stringify({head:current.head})+'\n');
  console.log('History restore, retained access, corruption, rollback, offline replay PASS',width);
 }catch(e){
  for(const [index,p] of pages.entries()){
   console.error('Page',index,await status(p).catch(()=>''));
   await p.screenshot({path:'problem-'+index+'.png'}).catch(()=>{});
  }
  throw e;
 }finally{await Promise.all(contexts.map(p=>p.close()));fs.rmSync(temp,{recursive:true,force:true})}
}

import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
const digest=b=>createHash('sha256').update(b).digest('hex');

export async function proofNotebook(browser,home,width){
 const page=await browser.newPage({viewport:{width,height:width<500?844:950},acceptDownloads:true});
 page.setDefaultTimeout(14000);
 const errors=[];
 page.on('pageerror',e=>errors.push(e.message));
 const wait=state=>page.waitForSelector('#proof-panel[data-state='+state+']');
 const state=()=>page.textContent('#proof-state');
 const row=n=>page.locator('#proof-rows details[data-name="'+n+'"]');
 const download=async id=>{
  const [f]=await Promise.all([page.waitForEvent('download'),page.click('#'+id)]);
  return readFileSync(await f.path());
 };
 const upload=async record=>page.setInputFiles('#proof-file',{name:'certificate.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(record))});
 const run=async()=>{
  await page.click('#run-fresh');await page.waitForSelector('#run-all:enabled');
  assert.equal(await page.locator('.cell-output .error').count(),0);
  const values=await page.locator('.cell-output .result').allTextContents();
  assert.equal(values.length,13,JSON.stringify(values));
  return values;
 };
 try{
  await page.goto(home+'/notebook/?example=proof');await wait('match');
  assert.equal(await state(),'Reference source matches');
  assert.equal(await page.locator('#proof-rows details').count(),13);
  assert.match(await page.textContent('#proof-result'),/−1.942 J/);
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
  const certificate=await download('proof-download');
  const receipt=JSON.parse(certificate);
  const notebook=await download('save-book'),lean=await download('proof-lean'),axioms=await download('proof-axioms');
  assert.equal(digest(notebook),receipt.source_sha256);
  assert.equal(digest(lean),receipt.lean_sha256);
  assert.equal(digest(axioms),receipt.axioms_sha256);
  assert.equal(receipt.prover.theorems.length,22);
  const results=await run();
  assert.match(results[8],/5\.25/);
  await row('reserve').locator('summary').click();
  assert.match(await row('reserve').innerText(),/budget and energy/);
  assert.match(await row('reserve').innerText(),/Bench supply tolerance S1/);
  await page.locator('#proof-panel').scrollIntoViewIfNeeded();
  for(const theme of ['light','dark']){
   await page.evaluate(t=>{
    document.documentElement.dataset.theme=t;
    document.documentElement.style.colorScheme=t;
   },theme);
   await page.evaluate(()=>Promise.all(document.getAnimations().filter(a=>a.effect?.getTiming().iterations===1).map(a=>a.finished.catch(()=>{}))));
   const ratios=await page.evaluate(()=>{
    function lum(rgb){
     return rgb.match(/[0-9]+/g).slice(0,3).map(x=>x/255).map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4).reduce((s,x,i)=>s+x*[.2126,.7152,.0722][i],0);
    }
    const ratio=(fg,bg)=>{
     const a=lum(getComputedStyle(document.querySelector(fg)).color);
     const b=lum(getComputedStyle(document.querySelector(bg)).backgroundColor);
     return (Math.max(a,b)+.05)/(Math.min(a,b)+.05);
    };
    return [ratio('#proof-state','#proof-panel'),ratio('#proof-rows details[open] strong','#proof-rows details[open]'),ratio('#proof-rows details[open] p','#proof-rows details[open]')];
   });
   assert(ratios.every(c=>c>=4.5),JSON.stringify({theme,ratios}));
   await page.screenshot({path:'proof-'+theme+'-'+width+'.png'});
  }
  await row('reserve').locator('button').click();
  assert(await page.evaluate(()=>document.activeElement.value.includes('let reserve')));
  console.log('Proof reference, linked assumptions, fresh reserve and four exports PASS',width);
  const source=page.locator('.cell[data-type=code] textarea').first();
  const s=await source.inputValue();
  await source.fill(s.replace('S1','S3'));
  await wait('stale');
  assert.equal(await row('supply').getAttribute('data-change'),'edited');
  const dependent=await page.locator('#proof-rows [data-change=dependent]').evaluateAll(rs=>rs.map(r=>r.dataset.name));
  assert.deepEqual(dependent,['power','draw','energy','reserve','fraction']);
  assert.equal(await row('margin').getAttribute('data-change'),'same');
  await source.fill(s.replace('5.0','5.2'));await wait('stale');
  assert.match((await run())[8],/4\.05/);
  await wait('stale');
  await page.reload();await wait('stale');
  await source.fill(s);await wait('match');
  await upload(receipt);await page.waitForSelector('#proof-reference:visible');
  await wait('match');assert.match(await state(),/unverified/);
  const bad=structuredClone(receipt);bad.cells[2].dependencies[0].fingerprint='a'.repeat(64);
  await upload(bad);await page.waitForSelector('#proof-error:not(:empty)');
  assert.match(await state(),/unverified/);
  await page.click('#proof-reference');await wait('match');
  await page.click('#add-code');await wait('stale');
  assert.equal(await page.locator('#proof-rows [data-change=same]').count(),13);
  assert.deepEqual(errors,[]);
  writeFileSync('proof-'+width+'.json',JSON.stringify({width,dependent,results,notebook:digest(notebook),lean:digest(lean),axioms:digest(axioms),certificate:digest(certificate)})+'\n');
  console.log('Proof dependency edits, stale reload, recalculation, import boundaries and structural change PASS',width);
 }catch(error){
  console.log('Proof state',await state(),errors);
  throw error;
 }finally{await page.close()}
}

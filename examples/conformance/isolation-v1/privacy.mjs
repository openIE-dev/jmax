import assert from 'node:assert/strict';
export async function privacy(browser,home,width){
 const p=await browser.newPage({viewport:{width,height:920}});
 p.setDefaultTimeout(12000);
 const sample='fake-privacy-canary-48';
 const errors=[];
 p.on('pageerror',e=>errors.push(e.message));
 p.on('request',r=>{if((r.url()+(r.postData()||'')).includes(sample))errors.push('request')});
 const upload=(name,src,id='#upload')=>p.setInputFiles(id,{name,buffer:Buffer.from(src),mimeType:'text/plain'});
 const stored=()=>p.evaluate(()=>JSON.stringify(localStorage));
 const loaded=name=>p.waitForFunction(n=>JSON.parse(localStorage.getItem('jmax.studio.v1'))?.files.some(f=>f.name===n),name);
 const click=label=>p.locator('#modal').getByRole('button',{name:label,exact:true}).click();
 try{
  await p.goto(home+'/studio/');await p.waitForSelector('#run:enabled',{state:'attached'});
  await upload('local.jm','fn twice(x:f64)->f64:\n    return x*2.0');await loaded('local.jm');
  const link=()=>upload('incoming.jm','include("local.jm")\ntwice(21.0)');
  await link();await click('Cancel');
  assert(!(await stored()).includes('incoming.jm'));
  await link();await click('Allow and merge');await loaded('incoming.jm');
  await upload('pending.jm','include("later.jm")\n3');await loaded('pending.jm');
  await upload('later.jm','let value = 1');await click('Cancel');
  assert(!(await p.evaluate(()=>JSON.parse(localStorage.getItem('jmax.studio.v1')).files.map(f=>f.name))).includes('later.jm'));
  const secret='api_key='+sample;
  await upload('secret.jm','# '+secret);
  await p.locator('#modal:visible').getByText(/Sensitive content withheld/).waitFor();
  assert(!(await p.textContent('#modal')).includes(sample));await p.keyboard.press('Escape');
  if(width<900)await p.click('button[data-pane="side"]');
  await p.click('#study-open');await p.fill('#study-q',secret);await p.click('#study-start');
  assert.match(await p.textContent('#study-status'),/withheld/);
  assert.equal(await p.inputValue('#study-q'),'');
  await p.click('#study-close');await p.click('#study-open');
  await upload('invalid.json',JSON.stringify({password:sample}),'#study-receipt');
  await p.locator('#study-status').getByText(/withheld/).waitFor();
  assert(!(await stored()).includes(sample));assert(!(await p.textContent('body')).includes(sample));
  assert.deepEqual(errors,[]);
  console.log('Project permissions PASS',width);
 }finally{await p.close()}
}

import assert from 'node:assert/strict';
import fs from 'node:fs';
import {createHash} from 'node:crypto';
import {fieldModel,camera} from './field-model.js';
import {sample} from './field-volume.js';
const digest=b=>createHash('sha256').update(b).digest('hex');
const fixture=fs.readFileSync(new URL('./grid.jm',import.meta.url));
const small=fieldModel({shape:[3,2,2],data:[[0,2,5],[0,3],[0,4],[290,294,300,287,291,297,302,306,312,299,303,309]]});
const near=(a,b)=>assert(Math.abs(a-b)<1e-9,a+' vs '+b);
for(let i=0;i<=10;i++)for(let j=0;j<=6;j++)for(let k=0;k<=8;k++){
 const x=i/2,y=j/2,z=k/2;
 near(sample(small,(x-2.5)/5,(y-1.5)/5,(z-2)/5,{}),290+2*x-y+3*z)
}
const initial=small.initial();
for(const bad of [{pitch:91},{zoom:0},{pan:[0,NaN]},{grid:'x'},{mode:'Vectors'},{axis:3},{clip:[[2,0],[0,1],[0,1]]},{selection:[2,2,2]}])
 assert.throws(()=>small.restore({...initial,...bad}));
const front=camera({...initial,yaw:0,pitch:0},400,300);
near(front.project([0,-.5,0])[2],.5);
near(front.project([0,.5,0])[2],-.5);

export async function fields(browser,home,width){
 const config={viewport:{width,height:width===390?844:944},acceptDownloads:true};
 const stem='fields-'+width+'-',errors=[];
 const measurements={width,engine:browser.version(),modes:{},slices:[]};
 let page,box,graph,mode;
 const pane=async name=>{if(width===390)await page.click('button[data-pane="'+name+'"]')};
 const shot=name=>page.screenshot({path:stem+name+'.png'});
 const paint=async()=>page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
 const state=()=>graph.locator('metadata').evaluate(el=>JSON.parse(el.textContent));
 const read=()=>box.locator('output').innerText();
 const click=name=>box.getByRole('button',{name,exact:true}).click();
 const choose=async name=>{await mode.selectOption(name);await paint();assert.equal((await state()).mode,name)};
 const input=async (name,v)=>{
  const ctrl=box.getByRole('spinbutton',{name,exact:true});
  await ctrl.fill(String(v));await ctrl.press('Tab');await paint()
 };
 const point=async i=>{
  const q=await graph.locator('[data-index="'+i+'"]').evaluate(n=>({x:+n.getAttribute('cx'),y:+n.getAttribute('cy')}));
  await graph.click({position:q});await paint()
 };
 const save=async name=>{
  const [file]=await Promise.all([page.waitForEvent('download'),click(name)]);
  return fs.readFileSync(await file.path())
 };
 const open=async()=>{
  page=await browser.newPage(config);page.setDefaultTimeout(11000);
  page.on('pageerror',e=>errors.push(e.message));
  await page.goto(home+'/studio/?example=thermal');await pane('plot');
  box=page.locator('.field');graph=box.locator('.chart');mode=box.getByLabel('Field view');
  await graph.locator('svg').waitFor();await paint()
 };
 const upload=async (name,buffer)=>{
  await page.setInputFiles('#upload',{name,mimeType:'text/plain',buffer});
  await page.waitForFunction(n=>document.querySelector('#filename').textContent===n,name);
  await pane('edit');await page.click('#run');
  await page.waitForFunction(()=>!document.querySelector('#run').disabled);await pane('plot');
  await graph.locator('svg').waitFor();await paint()
 };
 const load=async buffer=>{
  await box.locator('input[type=file]').setInputFiles({name:'view.json',mimeType:'application/json',buffer});
  await paint()
 };
 try{
  await open();
  assert.deepEqual((await state()).selection,[12,8,6]);
  for(const name of ['Volume','Slice','Surface','Vectors']){
   await choose(name);
   const raster=graph.locator('image');
   if(name!=='Vectors'){
    const pixels=await raster.evaluate(async n=>{
     const image=new Image();image.src=n.getAttribute('href');await image.decode();
     const c=document.createElement('canvas');
     c.width=image.width;c.height=image.height;
     const ctx=c.getContext('2d');ctx.drawImage(image,0,0);
     const data=ctx.getImageData(0,0,c.width,c.height).data;
     let filled=0,hot=0;
     for(let i=0;i<data.length;i+=4)if(data[i+3]>12){filled++;if(data[i]>140)hot++}
     return {filled,hot}
    });
    assert(pixels.filled>1000&&pixels.hot>10,JSON.stringify(pixels));measurements.modes[name]=pixels
   }else{
    const arrows=await graph.locator('[data-index]').count();
    assert(arrows>100);measurements.modes.Vectors={arrows}
   }
   await shot(name.toLowerCase())
  }
  await choose('Slice');
  const slider=box.getByLabel('Slice position');
  await slider.press('ArrowRight');await paint();
  assert.equal((await state()).selection[2],7);
  await choose('Volume');
  const rect=await graph.boundingBox();
  await graph.click({position:{x:rect.width/2,y:rect.height/2}});await paint();
  const voxel=(await state()).selection;
  const [x,y,z]=voxel.map((v,j)=>(v-[12,8,6][j])/4);
  const rad=Math.PI/180;
  const right=x*Math.cos(32*rad)+y*Math.sin(32*rad);
  const up=(y*Math.cos(32*rad)-x*Math.sin(32*rad))*Math.sin(28*rad)+z*Math.cos(28*rad);
  assert(Math.hypot(right,up)<.22&&x>0&&y<0&&z>=0,JSON.stringify(voxel));
  const expected=290+28*Math.exp(-((x-.35*(z+1.5))**2+(y+.4)**2+(z+.4)**2));
  assert(Math.abs(parseFloat(await read())-expected)<.00051);
  measurements.voxel=voxel;
  await page.mouse.move(rect.x+rect.width/2,rect.y+rect.height/2);
  await page.mouse.down();await page.mouse.move(rect.x+rect.width/2+40,rect.y+rect.height/2+16);
  await page.mouse.up();await paint();assert.equal((await state()).yaw,52);assert.equal((await state()).pitch,36);
  await graph.press('Home');await paint();
  await graph.press('ArrowRight');await graph.press('Shift+ArrowUp');await graph.press('+');await paint();
  const camera=await state();assert.equal(camera.yaw,37);assert.deepEqual(camera.pan,[0,-.05]);assert.equal(camera.zoom,1.1);
  await graph.press('Home');await paint();
  await upload('grid.jm',fixture);
  const start=await state();assert.deepEqual(start.selection,[1,1,1]);
  await point(11);
  assert.deepEqual((await state()).selection,[2,1,1]);assert.match(await read(),/309 K.*3, -5, 4.*m\/s/);
  measurements.corner=await read();
  for(const name of ['Surface','Slice','Vectors','Volume']){
   await choose(name);assert.equal(await read(),measurements.corner)
  }
  await choose('Slice');
  for(let i=0;i<3;i++){
   await box.getByLabel('Slice axis').selectOption(String(i));await paint();
   const ids=await graph.locator('[data-index]').evaluateAll(nodes=>nodes.map(n=>+n.dataset.index).sort((a,b)=>a-b));
   assert.deepEqual(ids,[[2,5,8,11],[3,4,5,9,10,11],[6,7,8,9,10,11]][i]);
   measurements.slices.push(ids)
  }
  await choose('Vectors');await point(0);
  assert.match(await read(),/290 K.*0, 0, 0/);measurements.origin=await read();
  await box.locator('summary').click();
  await input('Azimuth',0);await input('Elevation',0);
  const xx=await graph.locator('[data-index]').evaluateAll(nodes=>[0,1,2].map(i=>+nodes.find(n=>+n.dataset.index===i).getAttribute('cx')));
  measurements.spacing=(xx[1]-xx[0])/(xx[2]-xx[0]);near(measurements.spacing,.4);
  await point(11);
  assert.deepEqual((await state()).selection,[2,0,1]);
  measurements.front=await read();
  await input('Min Y',2);assert.deepEqual((await state()).clip[1],[1,1]);
  assert.equal(await graph.locator('[data-index="8"]').count(),0);
  await point(11);assert.equal(await read(),measurements.corner);
  await input('Min Y',0);await input('Max X',4);
  assert.deepEqual((await state()).clip[0],[0,1]);
  assert.deepEqual((await state()).selection,[1,1,1]);
  await input('Azimuth',-37);await input('Elevation',41);await input('Zoom',1.2);
  await choose('Slice');
  await box.getByLabel('Slice axis').selectOption('1');await paint();
  const saved=await save('Save view'),svg=await save('SVG');
  fs.writeFileSync(stem+'camera.json',saved);fs.writeFileSync(stem+'slice.svg',svg);
  const snapshot=JSON.parse(saved);
  assert.deepEqual(snapshot,await state());assert(svg.includes('Temperature and velocity'));
  await page.close();await open();
  await load(saved);await box.getByRole('alert').filter({hasText:'Could not load'}).waitFor();
  assert.deepEqual(await state(),{...camera,yaw:32,zoom:1,pan:[0,0]});
  await upload('replay.jm',fixture);await load(saved);
  await page.waitForFunction(()=>document.querySelector('.field output')?.dataset.index==='10');
  await paint();assert.deepEqual(await state(),snapshot);
  await box.locator('summary').click();
  assert.deepEqual(await save('Save view'),saved);assert.deepEqual(await save('SVG'),svg);
  measurements.camera=digest(saved);measurements.svg=digest(svg);
  await shot('replay');
  await page.getByLabel('Figure',{exact:true}).selectOption('1');
  await paint();assert.equal((await state()).mode,'Surface');
  assert.match(await read(),/303 K/);
  await upload('matrix.jm',Buffer.from('plot surface [[1,2,3],[3,4,5],[1,2,3]], title="Test surface"'));
  assert.equal((await state()).mode,'Surface');assert.equal((await read()).trim(),'4');
  assert.deepEqual(errors,[]);
  fs.writeFileSync(stem+'results.json',JSON.stringify(measurements,null,2)+'\n');
  console.log('PASS fields, clipping, front pick, three slices and fresh camera replay',width)
 }catch(e){
  if(page&&!page.isClosed()){await shot('error');console.error(errors,await page.locator('#plot').innerText())}
  throw e
 }finally{await page?.close()}
}

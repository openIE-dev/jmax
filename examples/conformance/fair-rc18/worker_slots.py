"""Exercise the public Studio and Notebook workers with multiple offline tabs."""
import json, os, re
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

origin='https://charlot-lang.dev'
if not __debug__:raise ValueError("Keep assertions enabled")
boot="""async url=>{
 const w=window.kernel=new Worker(url,{type:'module'});
 window.send=data=>new Promise((resolve,reject)=>{
    const stop=setTimeout(()=>reject(Error("No reply")),30000);
    w.onmessage=e=>{clearTimeout(stop);resolve(e.data)};
    w.postMessage(data)
 });
 await new Promise((resolve,reject)=>{
   w.onerror=()=>reject(Error("Worker error"));
   w.onmessage=e=>e.data.ready?resolve():reject(Error("Failed startup"))
 });
}"""
exercise=r"""async ({tool,full})=>{
 function job(source){
   return tool==='studio'?{id:11,fresh:true,source}:
     {text:JSON.stringify({schema:'jmax.notebook.v1',cells:[{type:'code',source}]}),index:0,fresh:true,transfer:false}
 }
 if(full){
   const reply=await send(job('6*7'));
   if(reply.fatal!=='Four calculations are running. Stop one or retry shortly.')throw Error('Missing saturation notice');
   return 'busy'
 }
 async function recover(){
   const report=(await send(job('6*7'))).report;
   if(!report?.ok||report.result?.numeric!==42)throw Error('No clean recovery')
 }
 await recover();
 const marker='sessionId=JMAX_CONTROL_719';
 const jobs=[
   [job(marker),'Sensitive content withheld.'],
   [{network:true,name:'a.s1p',source:' '.repeat(10000001)},'Input exceeds'],
   [{network:true,name:'n'.repeat(4097),source:''},'Input exceeds'],
   [{network:true,name:marker,source:''},'Sensitive content withheld.']
 ];
 if(tool==='studio')jobs.push(
   [{learning:marker},'Sensitive content withheld.'],
   [{site:marker},'Sensitive content withheld.'],
   [{model:marker},'Sensitive content withheld.'],
   [{profile:{script:marker,plan:[]}},'Sensitive content withheld.'],
   [{sweep:['1',marker]},'Sensitive content withheld.'],
   [{sweep:['1'],band:marker},'Sensitive content withheld.'],
   [{sweep:['1'],band:'x'.repeat(4097)},'Invalid sweep'],
   [{iq:new Float64Array(513),calibration:[1,2,3,4,5]},'Invalid IQ'],
   [{iq:new Float64Array(512),calibration:[1,2,3,4,NaN]},'Invalid IQ'],
   [{profile:{plan:Array(501).fill({})}},'Profile exceeds'],
   [{profile:{plan:[],script:' '.repeat(1500001)}},'Input exceeds'],
   [{model:' '.repeat(2097153)},'Input exceeds']
 );
 for(const [task,text] of jobs){
   const reply=await send(task);
   if(!reply.fatal?.startsWith(text)||JSON.stringify(reply).includes('JMAX_CONTROL_719'))throw Error('Worker refusal '+text);
   await recover()
 }
 return jobs.length
}"""
results=[]
with sync_playwright() as engine:
    browser=engine.chromium.launch(executable_path=os.environ['CHROMIUM_PATH'])
    for width in [390,1280]:
        ctx=browser.new_context(service_workers='block',viewport=dict(width=width,height=880))
        tabs={}
        for tool in ('notebook','studio'):
            page=tabs[tool]=ctx.new_page()
            with page.expect_event('worker',timeout=60000) as event:
                assert page.goto(origin+'/'+tool+'/',wait_until='domcontentloaded',timeout=60000).ok
            url=event.value.url
            assert url.startswith(origin+'/') and re.fullmatch('/'+tool+r'-kernel\.[0-9a-f]+\.js',urlsplit(url).path)
            page.evaluate(boot,url)
        ctx.set_offline(True)
        # Lock owner must have the same storage partition as both workers.
        holder=tabs['notebook']
        holder.evaluate("""async ()=>{
          window.unlock=[];
          window.locks=[];
          for(let i=0;i<4;i++)await new Promise(resolve=>{
            locks.push(navigator.locks.request('jmax-compute-'+i,()=>new Promise(end=>{
              unlock.push(end);resolve()
            })))
          })
        }""")
        for tool,page in tabs.items():
            assert page.evaluate(exercise,dict(tool=tool,full=True))=='busy'
        holder.evaluate("async()=>{unlock.pop()();await locks.pop()}")
        for tool,page in tabs.items():
            count=page.evaluate(exercise,dict(tool=tool,full=False))
            result=dict(width=width,tool=tool,slots=4,available_after=1,refusals=count,recoveries=count+1)
            print(result,flush=True)
            results.append(result)
        holder.evaluate("async()=>{unlock.forEach(f=>f());await Promise.all(locks)}")
        ctx.close()
    browser.close()
Path('slots.json').write_text(json.dumps(results,indent=2)+'\n')

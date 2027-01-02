"""Exercise the public app's exact worker URLs in a temporary Chromium context."""
from pathlib import Path
from urllib.parse import urlparse
import json,math,os,re
from playwright.sync_api import sync_playwright

def load(name):return json.loads(Path(name+'.json').read_text())
cases=load('controls')|load('cases')
report=load('native-report')
assert report['binary']=='36df12f1874e5e91530a69dc3c80519bf16f6735ede8d20a8896409385c4b2d6'
native={k:r['value'] for k,r in report['answers'].items()}
assert __debug__ and set(cases)==set(native) and len(cases)==124
def close(x,y):
    if isinstance(x,list) and isinstance(y,list):
        return len(x)==len(y) and all(close(l,r) for l,r in zip(x,y))
    return type(x) in (int,float) and type(y) in (int,float) and math.isclose(x,y,rel_tol=1e-10,abs_tol=1e-10)

home='https://charlot-lang.dev'
records=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ['CHROMIUM_PATH'])
    for width in (390,1280):
      for tool in ('notebook','studio'):
        context=browser.new_context(service_workers='block',viewport=dict(width=width,height=900))
        page=context.new_page()
        with page.expect_event('worker',timeout=60000) as event:
            res=page.goto(home+'/'+tool+'/',timeout=60000,wait_until='domcontentloaded')
        assert res.ok
        path=urlparse(event.value.url)
        assert path.netloc==urlparse(home).netloc and re.fullmatch('/'+tool+r'-kernel\.[a-f0-9]+\.js',path.path),path
        print(width,path.path,flush=True)
        page.evaluate("""url => new Promise((resolve,reject)=>{
            const worker=window.studyWorker=new Worker(url,{type:'module'});
            const timeout=setTimeout(()=>reject(Error('Worker startup timeout')),45000);
            worker.onerror=()=>reject(Error('Worker load failed'));
            worker.onmessage=e=>{clearTimeout(timeout);e.data.ready?resolve():reject(Error('Worker unavailable'))}
        })""",path.path)
        context.set_offline(True)
        result=page.evaluate(r"""async ({tool,cases})=>{
          const worker=window.studyWorker;
          function send(job){return new Promise((resolve,reject)=>{
            const timer=setTimeout(()=>reject(Error('Worker request timeout')),15000);
            worker.onmessage=e=>{clearTimeout(timer);resolve(e.data)};
            worker.postMessage(job)
          })}
          function job(source,id=101){
            return tool==='studio'?{source,id,fresh:true}:{text:JSON.stringify({
                schema:'jmax.notebook.v1',cells:[{type:'code',source}]}),index:0,fresh:true,transfer:false}
          }
          let records={};
          for(const [name,expression] of Object.entries(cases)){
            const {report}=await send(job(expression));
            records[name]=report?.ok && !report.result?.truncated ? report.result.numeric : null
          }
          const exercises={
            negative:'hann(-1)', fractional:'blackman(1.25)', length:'hamming(1000001)',
            product:'matmul(ones(1001,1),ones(1,1001))',
            compute:'matmul(ones(150,150),ones(150,150))', result:'hann(262145)',
            nesting:'('.repeat(33)+'1'+')'.repeat(33), operators:'1+'.repeat(65)+'1'
          };
          const recovery={};
          for(const [name,source] of Object.entries(exercises)){
            const attempts=[];
            for(let i=0;i<2;i++){
              const reply=await send(job(source));
              const after=await send(job('6*7'));
              if(after.report?.result?.numeric!==42)throw Error('Recovery '+name);
              const reason=reply.report?.error || reply.fatal || '';
              attempts.push({blocked:reply.report?.ok===false||!!reply.fatal,
                             reason:String(reason).slice(0,100),after:42})
            }
            if(!attempts.every(a=>a.blocked && a.reason) ||
               JSON.stringify(attempts[0])!==JSON.stringify(attempts[1]))
              throw Error('Inconsistent refusal '+name);
            recovery[name]=attempts;
          }
          let checks=[];
          for(const msg of [job('sessionId=JMAX_TEST_SAMPLE_831'),
                           tool==='studio'?{source:' '.repeat(1500001)}:{text:' '.repeat(10000001)}]){
            const blocked=await send(msg), after=await send(job('6*7',102));
            if(!blocked.fatal || JSON.stringify(blocked).includes('JMAX_TEST_SAMPLE_831') ||
               after.report?.result?.numeric!==42)throw Error('Refusal or recovery failed')
            checks.push(blocked.fatal.slice(0,100))
          }
          const studio=tool==='studio', field=studio?'source':'text';
          const limit=studio?1500000:10000000;
          const exact=job('6*7');
          exact[field]=exact[field].padEnd(limit);
          const boundary=await send(exact);
          const over={...exact,[field]:exact[field]+' '};
          for(let i=0;i<2;i++){
            const refusal=await send(over);
            if(refusal.fatal!=='Input exceeds the worker budget.' ||
               (await send(job('6*7'))).report?.result?.numeric!==42)
              throw Error('Worker budget recovery');
          }
          if(boundary.report?.result?.numeric!==42)
            throw Error('Exact boundary '+JSON.stringify(boundary).slice(0,200));
          const assigned=await send(job('let isolatedProbe = 1729\nisolatedProbe'));
          if(assigned.report?.result?.numeric!==1729)throw Error('Binding setup '+JSON.stringify(assigned).slice(0,180));
          const absent=await send(job('isolatedProbe'));
          if(absent.report?.ok!==false||JSON.stringify(absent).includes('1729'))
            throw Error('New project retained a binding');
          if(studio){
            const batch=Array(8).fill('6*7'.padEnd(187500));
            const result=await send({sweep:batch});
            if(result.batch?.length!==8||!result.batch.every(x=>x.result?.numeric===42))
              throw Error('Exact sweep boundary');
            const longer=batch.slice();longer[0]+=' ';
            for(const [sweep,reason] of [[longer,'Sweep exceeds the worker budget.'],
                     [Array(9).fill('6*7'),'Invalid sweep batch.']]){
              const denied=await send({sweep});
              if(denied.fatal!==reason||(await send(job('6*7'))).report?.result?.numeric!==42)
                throw Error('Sweep refusal or recovery');
            }
          }
          worker.terminate();
          return {recovery,records,checks,limit,refusals:2,fresh:true,sweep:studio?8:null}
        }""",dict(tool=tool,cases={k:v['input'] for k,v in cases.items()}))
        bad=[k for k,v in native.items() if not close(v,result['records'].get(k))]
        records.append(dict(width=width,tool=tool,path=path.path,unsupported=bad,**result))
        print(width,tool,124-len(bad),'of 124',bad, result['checks'],flush=True)
        context.close()
    Path('worker-results.json').write_text(json.dumps(dict(browser=browser.version,native=report["binary"],runs=records),indent=2,sort_keys=True,allow_nan=False)+'\n')
    browser.close()

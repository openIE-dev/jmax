"""Run in Chrome on Apple silicon. Require a hardware-backed browser adapter."""
from check import *
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright
from functools import partial
from tempfile import TemporaryDirectory
import sys

server=ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory="site"))
Thread(target=server.serve_forever,daemon=True).start()
url=sys.argv[1] if len(sys.argv)>1 else f"http://127.0.0.1:{server.server_port}/accelerators.html"
result=dict(engines={},limits={},fallbacks=[],automatic="webgpu")
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel="chrome")
    result["browser"]=browser.version
    page=browser.new_page(viewport=dict(width=1300,height=970))
    errs=[]
    page.on("pageerror",lambda err:errs.append(str(err)))
    page.on("console",lambda m: print(m.type,m.text[:220],flush=True) if m.type=="error" else None)
    page.goto(url)
    page.locator("#export:enabled,#status[data-error]").first.wait_for(timeout=30000)
    status=page.locator("#status").inner_text()
    print(status,flush=True)
    require("WebGPU" in status and "fallback" not in status,"automatic WebGPU "+str(errs))
    result["adapter"]=page.evaluate('''async()=>{const a=await navigator.gpu.requestAdapter();const i=a.info;return {
       vendor:i.vendor,architecture:i.architecture,fallback:i.isFallbackAdapter,maxBuffer:a.limits.maxBufferSize,
       maxBinding:a.limits.maxStorageBufferBindingSize}}''')
    require(result["adapter"]["fallback"]==False and result["adapter"]["vendor"]=="apple","non-Apple adapter")
    result["url"]=url if url.startswith("https") else "localhost"
    def current():
        with page.expect_download() as event:
            page.click("#export")
        return json.loads(event.value.path().read_text())
    validate(current(),"webgpu",719)
    Path("results").mkdir(exist_ok=True)
    for width in [1300,390]:
        page.set_viewport_size({"width":width,"height":970})
        require(page.evaluate("document.documentElement.scrollWidth<=innerWidth") and not errs,"overflow or errors")
        page.screenshot(path=f"results/{width}.png",full_page=True)
    def execute(req,mode,reject=None):
        text=req if isinstance(req,str) else json.dumps(req,separators=(",",":"))
        response=page.evaluate('''async ([src,mode])=>{
          try{return {report:await (await import("./compute/engine.js")).train(src,mode)}}
          catch(e){return {err:String(e)}}
        }''',[text,mode])
        if reject:
            require(reject in response.get("err",""),str(response)[:160])
            return response["err"]
        require("report" in response,str(response)[:160])
        return response["report"]
    for kind in ["webgpu","wasm"]:
        mode=BACKENDS[kind][0]
        group=result["engines"][kind]={}
        for seed in SEEDS:
            req=case(seed)
            report=execute(req,mode)
            group[str(seed)]=dict(report=report,comparison=validate(report,kind,seed))
            print(kind,seed,group[str(seed)]["comparison"],flush=True)
            for row in req["test"]:row[-1]=1-row[-1]
            changed=execute(req,mode)
            require(all(changed[k]==report[k] for k in ["loss","weights","temperature","validation_nll"])
                    and changed["raw"]["brier"]!=report["raw"]["brier"],"split isolation")
        rejected={key:execute(req,mode,reason) for key,req,reason in boundaries()}
        accepted=execute(at_limit(),mode)
        validate_limit(accepted)
        result["limits"][kind]=dict(rejected=rejected,accepted=accepted)
    page.select_option("#data","20261215")
    page.select_option("#backend","cpu")
    page.click("#run")
    page.locator("#export:enabled").wait_for()
    validate(current(),"wasm",20261215)
    page.select_option("#data","custom")
    page.set_input_files("#file",dict(name="bad.json",mimeType="application/json",buffer=b"{}"))
    page.click("#run")
    page.locator("#status[data-error]").wait_for()
    require(page.locator("#export").is_disabled(),"stale download")
    page.set_input_files("#file",str(ROOT/"input-719.json"))
    page.click("#run")
    page.locator("#export:enabled").wait_for()
    validate(current(),"wasm",719)
    page.evaluate("() => {const b=document.querySelector('#run'); b.click(); b.click()}")
    require(page.locator("#export").is_disabled(),"cancel failed")
    page.evaluate("Object.defineProperty(navigator,'gpu',{value:undefined,configurable:true})")
    execute(case(719),"webgpu","unavailable")
    auto=execute(case(719),"auto")
    reason=auto.pop("fallback")
    require(auto==result["engines"]["wasm"]["719"]["report"],"fallback wrong")
    result["fallbacks"].append(dict(backend="cpu",strict=True,reason=reason))
    require(not errs,errs)
    browser.close()
server.shutdown()
replay(result)
Path("results/browser.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print("PASS physical WebGPU, WASM, unavailable adapter, strict rejection, local import, cancellation and recovery")

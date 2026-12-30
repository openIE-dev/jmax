from playwright.sync_api import sync_playwright
import os,re
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ["CHROMIUM_PATH"],args=["--enable-unsafe-webgpu","--use-angle=swiftshader","--enable-features=Vulkan","--use-vulkan=swiftshader"])
    page=b.new_page()
    page.on("pageerror",lambda e:print(str(e)[:160]))
    page.goto("http://127.0.0.1:19838/")
    page.wait_for_function("window.__viz_ready || document.getElementById('err').textContent",timeout=14000)
    assert page.evaluate("!!window.__viz_ready"),page.inner_text("#err")
    assert page.locator("canvas").count()==2
    r=page.locator("canvas").first.bounding_box()
    page.mouse.move(r["x"]+3,r["y"]+3)
    page.mouse.down()
    page.mouse.move(r["x"]+r["width"]-3,r["y"]+r["height"]-3)
    page.mouse.up()
    status=page.inner_text("#hud")
    print(status)
    assert re.search(r"brushed [1-9]\d* rows .*2 projections",status)
    page.locator("canvas").first.dblclick()
    assert "ready" in page.inner_text("#hud")
    print("PASS two linked projections, brush and reset in headless Chromium with software WebGPU")
    b.close()

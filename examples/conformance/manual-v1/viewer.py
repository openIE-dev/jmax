"""Exercise the actual standalone figures exported by replay.py, offline."""
import json
import os
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright

def check(page, root, name, width):
    page.goto((root/name/"index.html").as_uri())
    page.wait_for_function("Array.from(document.images).every(img=>img.complete && img.naturalWidth>0)")
    count = page.locator("section").count()
    assert count == (2 if name=="dist" else 1), (name,count)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    for i in range(count):
        panel=page.locator("section").nth(i)
        view=panel.locator(".view")
        scale=panel.locator("output")
        img=panel.locator("img")
        assert scale.inner_text()=="100%"
        panel.locator(".plus").click()
        assert scale.inner_text()=="150%"
        panel.locator(".minus").click()
        assert scale.inner_text()=="100%"
        view.focus()
        view.press("+")
        before=img.get_attribute("style")
        view.press("ArrowLeft")
        assert before!=img.get_attribute("style")
        view.press("Home")
        view.scroll_into_view_if_needed()
        rect=view.bounding_box()
        x=rect["x"]+rect["width"]*.25
        y=rect["y"]+rect["height"]*.25
        page.mouse.move(x,y)
        page.keyboard.down("Shift")
        page.mouse.down()
        page.mouse.move(x+rect["width"]*.35,y+rect["height"]*.35,steps=4)
        page.mouse.up()
        page.keyboard.up("Shift")
        assert int(scale.inner_text().rstrip("%"))>200
        before=img.get_attribute("style")
        page.mouse.move(x,y)
        page.mouse.down()
        page.mouse.move(x+25,y+10,steps=2)
        page.mouse.up()
        assert img.get_attribute("style")!=before
        view.dblclick()
        assert scale.inner_text()=="100%"
        # Chromium treats file:// siblings as distinct origins. Some versions
        # navigate to JSON rather than firing a download event in offline mode.
        for j, filename in enumerate((f"figure_{i}.svg", f"viz_{i}.json" if count>1 else "viz.json")):
            link=panel.locator("a").nth(j)
            target=root/name/filename
            assert link.evaluate("a=>a.href")==target.as_uri()
            assert link.get_attribute("download") is not None
            assert target.stat().st_size>0
        data=json.loads(target.read_text())
        assert data.get("matrix") or data.get("series")
        if name=="descent":
            assert data["levels"]>0 and len(data["path"])>1
        if name=="playground":
            assert len(data["series"][0]["points"])>=399
    return count

with sync_playwright() as runtime:
    browser=runtime.chromium.launch(executable_path=os.environ.get("CHROME"))
    for directory in sys.argv[1:]:
        root=Path(directory).resolve()
        for width in (390,1350):
            errors=[]
            p=browser.new_page(viewport={"width":width,"height":960},offline=True)
            p.set_default_timeout(8000)
            p.on("request",lambda r: errors.append(r.url) if not r.url.startswith("file:") else None)
            p.on("pageerror",lambda e: errors.append(str(e)))
            panels={name:check(p,root,name,width) for name in ("playground","dist","flow","descent","spec")}
            assert not errors,errors
            p.close()
            print(json.dumps(dict(run=root.name,width=width,panels=panels,errors=errors),sort_keys=True))
    browser.close()

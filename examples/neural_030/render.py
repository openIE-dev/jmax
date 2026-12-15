"""Verify the offline report and its plotted points against the run."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import sys,json,hashlib,math
from report import render

doc=json.loads(Path("neural-vulkan.json").read_text())["runs"][0]["cpu"]
report=Path("calibration.html").resolve()
report.write_text(render(doc))
with sync_playwright() as engine:
    browser=engine.chromium.launch(executable_path=sys.argv[1])
    for width in (390,1280):
        page=browser.new_page(viewport={"width":width,"height":920},offline=True)
        errors=[]
        page.on("pageerror",lambda err: errors.append(str(err)))
        page.goto(report.as_uri())
        assert page.locator("h1").inner_text().endswith(f'{abs(doc["calibrated"]["nll"]-doc["raw"]["nll"]):.5f}')
        assert page.locator("svg").count()==2
        assert page.locator("table").first.locator("tbody tr").count()==4
        for key in ("nll","accuracy","brier","ece"):
            for group in ("raw","calibrated"):
                assert f"{doc[group][key]:.5f}" in page.locator("table").first.inner_text()
        points=page.locator("polyline").get_attribute("points").split()
        assert len(points)==len(doc["loss"])
        for i,x in enumerate(points):
            a,b=map(float,x.split(","))
            assert abs(a-59-365*i/(len(points)-1))<0.001
            assert abs(b-220+200*doc["loss"][i]/max(doc["loss"]))<0.001
        for tag,key,offset in [("rect","raw",6),("circle","calibrated",0)]:
            coords=page.locator(tag).evaluate_all("(a)=>a.map(e=>[e.getAttribute('x')||e.getAttribute('cx'),e.getAttribute('y')||e.getAttribute('cy')])")
            for (x,y),(n,s,k) in zip(coords,[r for r in doc[key]["reliability"] if r[0]],strict=True):
                assert abs(float(x)+offset-59-365*s/n)<0.01 and abs(float(y)+offset-220+200*k/n)<0.01
        page.screenshot(path=f"calibration-{width}.png",full_page=True)
        page.locator("summary").click()
        assert page.locator("details tbody tr").first.is_visible()
        assert not errors and page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        print("PASS calibration report",width,hashlib.sha256(report.read_bytes()).hexdigest())
        page.close()
    browser.close()

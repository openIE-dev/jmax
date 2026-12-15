"""Inspect every case and replay the actual offline browser downloads."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright
from report import render

exe=Path(sys.argv[2]).resolve()
data=json.loads(Path("integral-results.json").read_text())
assert data["binary"]==sha256(exe.read_bytes()).hexdigest()
doc=Path("integrals.html").resolve()
doc.write_text(render(data),encoding="utf-8")
with sync_playwright() as pw, TemporaryDirectory() as tmp:
    browser=pw.chromium.launch(executable_path=sys.argv[1])
    for width in (390,1280):
        p=browser.new_page(viewport=dict(width=width,height=970),offline=True,accept_downloads=True)
        errors=[]
        p.on("pageerror",lambda e:errors.append(str(e)))
        p.goto(doc.as_uri())
        p.locator("#next").click()
        assert p.locator("#case").input_value()=="pulse-12"
        p.locator("#prev").click()
        assert p.locator("#case").input_value()=="pulse-11"
        for i,(k,v) in enumerate(data["results"].items()):
            # Keep each browser context below Chromium's automatic download limit.
            if i and i%8==0:
                p.close()
                p=browser.new_page(viewport=dict(width=width,height=970),offline=True,accept_downloads=True)
                p.on("pageerror",lambda e:errors.append(str(e)))
                p.goto(doc.as_uri())
            p.select_option("#case",k)
            assert json.loads(p.locator("#record").text_content())==v
            assert p.locator("#expr").inner_text()==v["input"]
            assert p.locator("#steps details").count()==len(v["steps"])
            assert p.locator("#plot").is_visible()==k.startswith("pulse-")
            assert p.locator("#status").text_content()==v["status"]
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"), k
            assert not errors,errors
            with p.expect_download(timeout=10000) as download:
                p.locator("#download").click()
            dest=Path(tmp)/(k+".json")
            download.value.save_as(dest)
            assert json.loads(dest.read_text())==v
            res=subprocess.check_output([exe,"replay-integral",dest,"--expect",v["input"]],timeout=12)
            assert json.loads(res)["matched"]
        p.select_option("#case","pulse-11" if width==1280 else "pulse-14")
        p.screenshot(path=f"integrals-{width}.png",full_page=True)
        print("PASS integrals browser",width,38,"CLI downloads",sha256(doc.read_bytes()).hexdigest())
        p.close()
    browser.close()

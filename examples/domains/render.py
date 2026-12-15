"""Inspect every recorded case with the network disabled."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
from report import render
from verify_domains import controls

data=json.loads(Path("domains-results.json").read_text())
doc=Path("domains.html").resolve()
doc.write_text(render(data),encoding="utf-8")
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=sys.argv[1])
    for width in (390,1280):
        page=browser.new_page(viewport=dict(width=width,height=950),offline=True)
        errors=[]
        page.on("pageerror",lambda e: errors.append(str(e)))
        page.goto(doc.as_uri())
        page.locator("#next").click()
        assert page.locator("#case").input_value()=="inconsistent"
        page.locator("#prev").click()
        assert page.locator("#case").input_value()=="symmetric"
        page.locator("summary").click()
        for k,expr,ref in controls():
            page.select_option("#case",k)
            row=data["results"][k]
            assert page.locator("#cmd").inner_text()==f"jmax eval '{expr}'"
            assert json.loads(page.locator("#record").inner_text())==dict(jmax=row,sympy=ref)
            assert page.locator(".plot").count()==(len(row["branches"]) if "branches" in row else 2+int("solution" in row))
            if k=="identity":
                assert page.locator(".open").count()==4
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), k
            assert not errors, errors
        page.locator("summary").click()
        page.select_option("#case","symmetric" if width>400 else "identity")
        page.screenshot(path=f"domains-{width}.png",full_page=True)
        print("PASS domains browser",width,30,"cases",sha256(doc.read_bytes()).hexdigest())
        page.close()
    browser.close()

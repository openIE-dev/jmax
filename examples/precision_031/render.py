"""Inspect all 54 saved numerical results in an offline browser."""
import json,sys
from hashlib import sha256
from pathlib import Path
from playwright.sync_api import sync_playwright
from report import render
data=json.loads(Path("precision-results.json").read_text())
pagefile=Path("precision.html").resolve()
pagefile.write_text(render(data))
with sync_playwright() as browser:
    chrome=browser.chromium.launch(executable_path=sys.argv[1])
    for width in (390,1280):
        p=chrome.new_page(viewport={"width":width,"height":960},offline=True)
        errors=[]
        p.on("pageerror",lambda err: errors.append(str(err)))
        p.goto(pagefile.as_uri())
        assert p.locator("#case").input_value()=="small-residual"
        p.locator("summary").click()
        for d,results in data["runs"].items():
            p.select_option("#digits",d)
            for key,row in results.items():
                p.select_option("#case",key)
                assert json.loads(p.locator("#record").inner_text())==row
                assert p.locator("#cmd").inner_text()==f"jmax eval --digits {d} '{row['input']}'"
                assert p.locator("#plane circle").count()==len(row.get("roots",[]))
                if "decimal" in row:
                    assert row["decimal"] in p.locator("#value").inner_text()
                assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
                assert p.locator("#reference").inner_text() and not errors
        p.locator("summary").click()
        p.select_option("#case","roots-quartic" if width>400 else "small-residual")
        p.screenshot(path=f"precision-{width}.png",full_page=True)
        print("PASS precision browser",width,"54 cases",sha256(pagefile.read_bytes()).hexdigest())
        p.close()
    chrome.close()

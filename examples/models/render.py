"""Check the rendered report offline in Chromium. Run after verify_models.py --save."""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from verify_models import check, digest, tables, validate

model=json.loads(Path("models-results.json").read_text())
report=Path("report.html").resolve()
check(digest(report.read_bytes())==model["report"],"report hash")
results=model["results"]
check(validate(results,Path("reference.txt").read_text())==172,"R controls")
with sync_playwright() as engine:
    browser=engine.chromium.launch(executable_path=sys.argv[1] if len(sys.argv)>1 else None)
    for width in (390,1280):
        page=browser.new_page(viewport={"width":width,"height":890},offline=True)
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.goto(report.as_uri())
        check(page.locator("section").count()==5 and page.locator("figure svg").count()==4,"sections or charts")
        check(page.evaluate("document.documentElement.scrollWidth <= innerWidth"),"page overflow")
        check(page.locator("figure svg").evaluate_all("""plots=>plots.every(p=>p.getBoundingClientRect().width>200 &&
             p.querySelectorAll('path')[1].getBBox().height>0)"""),"empty plot")
        visible=page.locator("section").evaluate_all("""nodes=>nodes.map(section=>[section.querySelector('h2').innerText,
            Array.from(section.querySelectorAll('td')).map(td=>[td.dataset.key,td.innerText,td.getBoundingClientRect().height])])""")
        actual={}
        for name,cells in visible:
            actual[name]={}
            for key,text,h in cells:
                check(h>0 and text and key not in actual[name],"missing or duplicate cell")
                try:
                    value=json.loads(text)
                except ValueError:
                    value=text
                actual[name][key]=value
        check(actual==tables(results) and not errors,"visible data mismatch")
        page.screenshot(path=f"models-{width}.png")
        print("PASS offline Chromium",width,"5 analyses, 4 plots,",sum(map(len,actual.values())),"cells",model["report"])
        page.close()
    browser.close()

from pathlib import Path
from playwright.sync_api import sync_playwright
import json,os,sys
path=Path(__file__).resolve().parent.parent/"docs/src/reference/dashboard.html"
url=sys.argv[1] if len(sys.argv)>1 else path.as_uri()
with sync_playwright() as tool:
 browser=tool.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'))
 for width in (390,1280):
  page=browser.new_page(viewport={"width":width,"height":860})
  errors=[]
  page.on("pageerror",lambda x:errors.append(x))
  page.goto(url)
  data=json.loads(page.locator('#dataset').text_content())
  n=sum(r["credit"] for r in data["rows"])
  total=page.locator('#total').inner_text()
  assert total==f"{n/120:.1%}".replace(".0%","%")
  assert page.locator('details').count()==24 and page.locator('article').count()==120
  def check():
   assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
   assert not errors,errors
   assert page.locator('#total').inner_text()==total
  check()

  page.click('#expand')
  assert page.locator('details[open]').count()==24
  check()
  page.click('#expand')
  assert page.locator('details[open]').count()==0
  page.select_option('#state','remaining')
  assert page.locator('article').count()==120-n
  page.select_option('#phase','1')
  assert page.locator('article').count()==sum(r["phase"]==1 and not r['credit'] for r in data['rows'])
  page.fill('#query','nonmatching-phrase-000')
  assert page.locator('#empty').is_visible()
  page.click('button[type=reset]')
  page.fill('#query','B02')
  assert page.locator('article').count()==1
  assert page.locator('#B02').is_visible()
  page.evaluate("location.hash='A01'")
  page.wait_for_selector('#A01',state='visible')
  check()
  page.fill("#query","R")
  assert 1 < page.locator("details").count() < 24
  page.fill("#query","MathWorks Simulink")
  models = [r for r in data["rows"] if r["id"].startswith("R")]
  assert [r["id"] for r in models]==["R01","R02","R03","R04","R05"]
  for row in models:
   article=page.locator("#"+row["id"])
   assert article.is_visible()
   assert article.locator(".state").inner_text().lower()==row["state"]+" · "+row["completion"]
   assert article.locator(".proof a").count()==len(row["evidence"].split())
   if row["note"]:
    assert article.locator(".note").inner_text()==row["note"]
  for key in ("Active","Verified"):
   page.select_option("#state",key)
   matching=[r for r in models if r["state"]==key.lower()]
   for r in models:
    assert page.locator("#"+r["id"]).is_visible()==(r in matching)
   if matching:
    section=page.locator("details").filter(has=page.locator("#"+matching[0]["id"]))
    assert section.locator(".ratio").inner_text()==str(sum(r["credit"] for r in models))+"/5"
   check()
  page.select_option("#state","")
  group=[r for r in data["rows"] if r["id"].startswith("G")]
  for row in group:
   if row["id"] not in ("G03","G04") or not row["credit"]:
    continue
   page.fill("#query",row["id"])
   item=page.locator("#"+row["id"])
   assert item.is_visible()
   section=page.locator("details").filter(has=item)
   assert section.locator(".ratio").inner_text()==str(sum(r["credit"] for r in group))+"/5"
   anchors=item.locator(".proof a")
   assert anchors.evaluate_all("(a)=>a.map(el=>el.href)")==row["evidence"].split()
   assert set(anchors.all_inner_texts())=={"Fits and predictions","Independent comparisons",
                                           "Candidate tests","Production tests","Deployed files"}
   check()
  if data.get("coverage"):
   assert page.locator("#coverage").inner_text()==data["coverage"]
   page.fill("#query","B04")
   item=page.locator("#B04")
   assert item.is_visible() and item.locator(".note").inner_text()=="Verified on 0.1.31."
   row=next(r for r in data["rows"] if r["id"]=="B04")
   assert item.locator(".proof a").evaluate_all("(a)=>a.map(el=>el.href)")==row["evidence"].split()
   assert all("/0.1.31/" in link for link in row["evidence"].split())
   check()
   page.fill("#query","B05")
   item=page.locator("#B05")
   assert item.is_visible() and item.locator(".note").inner_text()=="Verified on 0.1.31."
   row=next(r for r in data["rows"] if r["id"]=="B05")
   assert item.locator(".proof a").evaluate_all("(a)=>a.map(el=>el.href)")==row["evidence"].split()
   assert all("/0.1.31/" in link for link in row["evidence"].split())
   check()
   page.fill("#query","E02")
   item=page.locator("#E02")
   assert item.is_visible() and item.locator(".note").inner_text()=="Verified on 0.1.31."
   row=next(r for r in data["rows"] if r["id"]=="E02")
   assert item.locator(".proof a").evaluate_all("(a)=>a.map(el=>el.href)")==row["evidence"].split()
   assert all("/0.1.31/" in link for link in row["evidence"].split())
   check()
   page.fill("#query","E03")
   item=page.locator("#E03")
   assert item.is_visible() and item.locator(".note").inner_text()=="Verified on 0.1.31."
   row=next(r for r in data["rows"] if r["id"]=="E03")
   assert item.locator(".proof a").evaluate_all("(a)=>a.map(el=>el.href)")==row["evidence"].split()
   assert all("/0.1.31/" in link for link in row["evidence"].split())
   check()
   page.fill("#query","E04")
   item=page.locator("#E04")
   assert item.is_visible() and item.locator(".note").inner_text()=="Verified on 0.1.31."
   row=next(r for r in data["rows"] if r["id"]=="E04")
   assert item.locator(".proof a").evaluate_all("(a)=>a.map(el=>el.href)")==row["evidence"].split()
   assert all("/0.1.31/" in link for link in row["evidence"].split())
   check()
   page.fill("#query","E05")
   item=page.locator("#E05")
   assert item.is_visible() and item.locator(".note").inner_text()=="Verified on 0.1.31."
   row=next(r for r in data["rows"] if r["id"]=="E05")
   assert item.locator(".proof a").evaluate_all("(a)=>a.map(el=>el.href)")==row["evidence"].split()
   assert all("/0.1.31/" in link for link in row["evidence"].split())
   check()
   page.fill("#query","F04")
   item=page.locator("#F04")
   assert item.is_visible() and item.locator(".note").inner_text()=="Verified on 0.1.31."
   row=next(r for r in data["rows"] if r["id"]=="F04")
   assert item.locator(".proof a").evaluate_all("(a)=>a.map(el=>el.href)")==row["evidence"].split()
   assert all("/0.1.31/" in link for link in row["evidence"].split())
   check()
   page.fill("#query","F05")
   item=page.locator("#F05")
   assert item.is_visible() and item.locator(".note").inner_text()=="Verified on 0.1.31."
   row=next(r for r in data["rows"] if r["id"]=="F05")
   assert item.locator(".proof a").evaluate_all("(a)=>a.map(el=>el.href)")==row["evidence"].split()
   assert all("/0.1.31/" in link for link in row["evidence"].split())
   check()
   page.fill("#query","G02")
   item=page.locator("#G02")
   assert item.is_visible() and item.locator(".note").inner_text()=="Verified on 0.1.31."
   row=next(r for r in data["rows"] if r["id"]=="G02")
   assert item.locator(".proof a").evaluate_all("(a)=>a.map(el=>el.href)")==row["evidence"].split()
   assert all("/0.1.31/" in link for link in row["evidence"].split())
   check()
   page.fill("#query","G05")
   item=page.locator("#G05")
   assert item.is_visible() and item.locator(".note").inner_text()=="Verified on 0.1.31."
   row=next(r for r in data["rows"] if r["id"]=="G05")
   assert item.locator(".proof a").evaluate_all("(a)=>a.map(el=>el.href)")==row["evidence"].split()
   assert all("/0.1.31/" in link for link in row["evidence"].split())
   check()
   page.fill("#query","H04")
   item=page.locator("#H04")
   assert item.is_visible() and item.locator(".note").inner_text()=="Verified on 0.1.31."
   row=next(r for r in data["rows"] if r["id"]=="H04")
   assert item.locator(".proof a").evaluate_all("(a)=>a.map(el=>el.href)")==row["evidence"].split()
   assert all("/0.1.31/" in link for link in row["evidence"].split())
   check()
   page.fill("#query","H03")
   item=page.locator("#H03")
   assert item.is_visible() and item.locator(".note").inner_text()=="Verified on 0.1.31."
   row=next(r for r in data["rows"] if r["id"]=="H03")
   assert item.locator(".proof a").evaluate_all("(a)=>a.map(el=>el.href)")==row["evidence"].split()
   assert all("/0.1.31/" in link for link in row["evidence"].split())
   check()
   page.fill("#query","A03")
   item=page.locator("#A03")
   assert item.is_visible() and "Verified on 0.1.32." in item.locator(".note").inner_text()
   row=next(r for r in data["rows"] if r["id"]=="A03")
   assert row["state"]=="verified" and row["credit"]==1
   assert item.locator(".proof a").evaluate_all("(a)=>a.map(el=>el.href)")==row["evidence"].split()
   assert all("/0.1.32/" in link for link in row["evidence"].split())
   check()
   page.fill("#query","A05")
   item=page.locator("#A05")
   assert item.is_visible() and "Verified on 0.1.33." in item.locator(".note").inner_text()
   row=next(r for r in data["rows"] if r["id"]=="A05")
   assert row["state"]=="verified" and row["credit"]==1
   assert item.locator(".proof a").evaluate_all("(a)=>a.map(el=>el.href)")==row["evidence"].split()
   assert all("/0.1.33/" in link for link in row["evidence"].split())
   check()
   page.fill("#query","X01")
   item=page.locator("#X01")
   assert item.is_visible() and "11 ecosystem profiles" in item.locator(".note").inner_text()
   row=next(r for r in data["rows"] if r["id"]=="X01")
   assert row["state"]=="verified" and row["credit"]==1
   assert item.locator(".proof a").evaluate_all("(a)=>a.map(el=>el.href)")==row["evidence"].split()
   assert all(name in row["evidence"] for name in ("catalog.json","controls.json","interfaces.json","manifest.json"))
   check()
   page.fill("#query","T03")
   item=page.locator("#T03")
   assert item.is_visible() and "WebGPU and CUDA" in item.locator(".note").inner_text()
   row=next(r for r in data["rows"] if r["id"]=="T03")
   assert row["state"]=="verified" and row["credit"]==1
   assert item.locator(".proof a").evaluate_all("(a)=>a.map(el=>el.href)")==row["evidence"].split()
   assert all(name in row["evidence"] for name in ("cpu.json","metal.json","cuda.json","browser.json","manifest.json"))
   check()
   page.fill("#query","T05")
   item=page.locator("#T05")
   assert item.is_visible() and "warm edits" in item.locator(".note").inner_text()
   row=next(r for r in data["rows"] if r["id"]=="T05")
   assert row["state"]=="verified" and row["credit"]==1
   assert item.locator(".proof a").evaluate_all("(a)=>a.map(el=>el.href)")==row["evidence"].split()
   assert all(name in row["evidence"] for name in ("raw.json","report.json","challenge.json"))
   check()
   page.fill("#query","S05")
   item=page.locator("#S05")
   assert item.is_visible() and "Eleven conversions" in item.locator(".note").inner_text()
   row=next(r for r in data["rows"] if r["id"]=="S05")
   assert row["state"]=="verified" and row["credit"]==1
   assert item.locator(".proof a").evaluate_all("(a)=>a.map(el=>el.href)")==row["evidence"].split()
   assert all(name in row["evidence"] for name in ("references.json","linux.json","mac.json"))
   check()
   page.fill("#query","L05")
   item=page.locator("#L05")
   assert item.is_visible() and "six signed revisions" in item.locator(".note").inner_text()
   row=next(r for r in data["rows"] if r["id"]=="L05")
   assert row["state"]=="verified" and row["credit"]==1
   assert item.locator(".proof a").evaluate_all("(a)=>a.map(el=>el.href)")==row["evidence"].split()
   assert all(name in row["evidence"] for name in ("phone.jmh","desktop.jmh","linux.json","mac.json"))
   check()
   page.fill("#query","K03")
   item=page.locator("#K03")
   assert item.is_visible() and "39 J watch" in item.locator(".note").inner_text()
   row=next(r for r in data["rows"] if r["id"]=="K03")
   assert row["state"]=="verified" and row["credit"]==1
   assert item.locator(".proof a").evaluate_all("(a)=>a.map(el=>el.href)")==row["evidence"].split()
   assert all(name in row["evidence"] for name in ("debug-390.json","debug-1350.json","debug-assets.log"))
   check()
   page.fill("#query","I04")
   item=page.locator("#I04")
   assert item.is_visible() and "Lean 4.36.0" in item.locator(".note").inner_text()
   row=next(r for r in data["rows"] if r["id"]=="I04")
   assert row["state"]=="verified" and row["credit"]==1
   assert item.locator(".proof a").evaluate_all("(a)=>a.map(el=>el.href)")==row["evidence"].split()
   assert "certificate.json" in row["evidence"] and "Bounds.lean" in row["evidence"]
   check()
   page.fill("#query","T04")
   item=page.locator("#T04")
   assert item.is_visible() and "128 seeded" in item.locator(".note").inner_text()
   row=next(r for r in data["rows"] if r["id"]=="T04")
   assert row["state"]=="verified" and row["credit"]==1
   assert item.locator(".proof a").evaluate_all("(a)=>a.map(el=>el.href)")==row["evidence"].split()
   assert "migration.json" in row["evidence"] and "host-b.json" in row["evidence"]
   check()
   page.fill("#query","K05")
   item=page.locator("#K05")
   assert item.is_visible() and "renderer crash" in item.locator(".note").inner_text()
   row=next(r for r in data["rows"] if r["id"]=="K05")
   assert row["state"]=="verified" and row["credit"]==1
   assert item.locator(".proof a").evaluate_all("(a)=>a.map(el=>el.href)")==row["evidence"].split()
   assert "access-results.json" in row["evidence"] and "access-site.log" in row["evidence"]
   check()
   for key in ("J02","J03","J04","J05"):
    page.fill("#query",key)
    item=page.locator("#"+key)
    assert item.is_visible() and "Studio only." in item.locator(".note").inner_text()
    row=next(r for r in data["rows"] if r["id"]==key)
    assert row["state"]=="verified" and row["credit"]==1
    assert item.locator(".proof a").evaluate_all("(a)=>a.map(el=>el.href)")==row["evidence"].split()
    assert "assistant-receipts.json" in row["evidence"] and "assistant-score.json" in row["evidence"]
    if key=="J05": assert "28 of 48" in row["note"]
    check()
   for key in ("K02","U05"):
    page.fill("#query",key)
    item=page.locator("#"+key)
    assert item.is_visible() and "Studio only." in item.locator(".note").inner_text()
    row=next(r for r in data["rows"] if r["id"]==key)
    assert row["state"]=="verified" and row["credit"]==1
    assert item.locator(".proof a").evaluate_all("(a)=>a.map(el=>el.href)")==row["evidence"].split()
    assert "project-live.log" in row["evidence"] and "project.json" in row["evidence"]
    check()
   page.fill("#query","Q02")
   item=page.locator("#Q02")
   assert item.is_visible() and "Studio only." in item.locator(".note").inner_text()
   row=next(r for r in data["rows"] if r["id"]=="Q02")
   assert row["state"]=="verified" and row["credit"]==1
   assert item.locator(".proof a").evaluate_all("(a)=>a.map(el=>el.href)")==row["evidence"].split()
   assert "site-390.geojson" in row["evidence"] and "site-1350.svg" in row["evidence"]
   check()
   page.fill("#query","M03")
   item=page.locator("#M03")
   assert item.is_visible() and "Studio only." in item.locator(".note").inner_text()
   row=next(r for r in data["rows"] if r["id"]=="M03")
   assert row["state"]=="verified" and row["credit"]==1
   assert item.locator(".proof a").evaluate_all("(a)=>a.map(el=>el.href)")==row["evidence"].split()
   assert "fields-390-camera.json" in row["evidence"] and "fields-1350-slice.svg" in row["evidence"]
   check()
   page.fill("#query","M05")
   item=page.locator("#M05")
   assert item.is_visible() and "Studio only." in item.locator(".note").inner_text()
   row=next(r for r in data["rows"] if r["id"]=="M05")
   assert row["state"]=="verified" and row["credit"]==1
   assert item.locator(".proof a").evaluate_all("(a)=>a.map(el=>el.href)")==row["evidence"].split()
   assert "publication-390-zoom.pdf" in row["evidence"] and "publication-1350-full.svg" in row["evidence"]
   check()
   page.fill("#query","M04")
   item=page.locator("#M04")
   assert item.is_visible() and "Studio only." in item.locator(".note").inner_text()
   row=next(r for r in data["rows"] if r["id"]=="M04")
   assert row["state"]=="verified" and row["credit"]==1
   assert item.locator(".proof a").evaluate_all("(a)=>a.map(el=>el.href)")==row["evidence"].split()
   assert "smith-390.csv" in row["evidence"] and "smith-1350.csv" in row["evidence"]
   page.fill("#query","H05")
   item=page.locator("#H05")
   assert item.is_visible() and "Wolfram kernel comparison pending" in item.locator(".note").inner_text()
   row=next(r for r in data["rows"] if r["id"]=="H05")
   assert row["state"]=="active" and int(row["credit"])==0 and "integrals.log" in row["evidence"]
   page.fill("#query","C05")
   item=page.locator("#C05")
   assert item.is_visible()
   assert item.locator(".note").inner_text()=="Verified on 0.1.17."
   row=next(r for r in data["rows"] if r["id"]=="C05")
   assert item.locator(".proof a").evaluate_all("(a)=>a.map(el=>el.href)")==row["evidence"].split()
   assert set(item.locator(".proof a").all_inner_texts())=={"Native results","WebAssembly results",
          "Platform checks","Studio exports","Candidate tests","Production tests","Deployed files"}
   check()
  row=next(r for r in data["rows"] if r["id"]=="K04")
  if row["credit"]:
   page.fill("#query","K04")
   article=page.locator("#K04")
   assert article.is_visible()
   assert set(article.locator(".proof a").all_inner_texts())=={"Cell measurements","Kernel and trace checks","Candidate tests","Production tests","Deployed files"}
   assert article.locator(".proof a").evaluate_all("(a)=>a.map(el=>el.href)")==row["evidence"].split()
   check()
  for key in ('S01', 'S02', 'S03', 'S04'):
   row=next(r for r in data["rows"] if r["id"]==key)
   if row["credit"]:
    page.fill("#query",key)
    article=page.locator("#"+key)
    assert article.is_visible()
    assert set(article.locator(".proof a").all_inner_texts())==({"Dispatch and timing samples","Julia and package checks"} if key=="S03" else {"Cross-language results","Ownership and platform checks"} if key=="S04" else {"Package locks and bundles","Platform and signature checks"})
    assert article.locator(".proof a").evaluate_all("(a)=>a.map(el=>el.href)")==row["evidence"].split()
    check()
  search=page.get_by_role("searchbox", name="Find a workflow")
  for key in ("O04","R02"):
   search.fill(key)
   article=page.locator('#'+key)
   assert article.is_visible()
   assert article.locator('.state').inner_text().lower()=='verified · 100%'
   assert article.get_by_role("link",name="Reference studies and shared sessions",exact=True).get_attribute('href').endswith('/session-rc15/README.md')
  for key in ("U02","U03","W05","X03"):
   search.fill(key)
   search.press("Enter")
   assert search.evaluate("el => el === document.activeElement")
   article=page.locator("#"+key)
   assert article.is_visible()
   report=article.get_by_role("link",name="Linux startup and workflow replay",exact=True)
   assert report.get_attribute("href").endswith("/replay-rc15/README.md")
   for n in range(6,16):
    report=article.get_by_role("link",name=f"Native rc.{n} report",exact=True)
    assert report.get_attribute("href").endswith(f"/release-rc{n}/README.md")
   check()
  page.fill("#query","W04")
  assert page.locator("#W04").is_visible()
  assert page.locator("#W04 .proof a").first.get_attribute("href").endswith("/window-v1/README.md")
  check()
  page.fill("#query","GNU Octave")
  assert page.locator("#B02").is_visible()
  page.fill('#query','Julia')
  assert page.locator('details').count()>1
  check()
  page.select_option('#state','Verified')
  assert page.locator('article').count()==page.locator('article .proof').count()>0
  assert page.locator('article .proof a').first.get_attribute('href').startswith('https://github.com/openIE-dev/jmax/')
  page.close()
  print('PASS',width,total,'24 workstreams, 120 criteria, filter invariants, direct links, evidence, no page overflow')
 browser.close()

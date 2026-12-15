"""Compare the JSON and visible HTML result tables to R. Python 3.11+."""
from html.parser import HTMLParser
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def validate(results, ref):
    expected = dict(line.split("\t") for line in ref.splitlines()[3:])
    got = {}
    km = results["outages"]
    check((km["method"], km["level"], km["interval_method"], km["se_method"], km["n"], km["events"], km["censored"])
          == ("kaplan_meier", 0.95, "log-log", "Greenwood", 12, 7, 5), "survival settings")
    for col, field in zip(("time","n.risk","n.event","n.censor","surv","se"),
                          ("time","risk","events","censored","survival","se")):
        got["km."+col] = [r[field] for r in km["curve"]]
    for i, label in enumerate(("lower","upper")):
        got["km."+label] = [r["interval"][i] for r in km["curve"]]
    got["km.median"] = [km["median"]]
    fit = results["power"]
    check(fit["method"] == "random_intercept" and fit["estimator"] == "REML" and fit["n"] == 23 and
          fit["converged"] is True and fit["boundary"] is False, "REML diagnostics")
    check([(g["group"],g["n"]) for g in fit["effects"]] == list(zip("ABCDEF",[4,3,4,4,3,5])), "site membership")
    got.update({"mixed.beta":fit["coefficients"], "mixed.se":fit["se"], "mixed.variance":fit["variance"],
                "mixed.site":[r["effect"] for r in fit["effects"]], "mixed.residual":fit["residuals"],
                "mixed.logLik":[fit["log_likelihood"]], "mixed.icc":[fit["icc"]]})
    for p in (0.5, 1, 5):
        b = results[f"transmissions_{p}"]
        check((b["method"], b["prior"], b["trials"], b["successes"], b["threshold"], b["future"], b["level"])
              == ("beta_binomial", [p,p], 40, 36, 0.9, 10, 0.95), "prior or threshold")
        mass = b["predictive"]
        check(abs(sum(mass)-1) < 1e-12 and all(0<=v<=1 for v in mass), "predictive normalization")
        got[f"bayes.{p}"] = [*b["posterior"],b["mean"],b["sd"],*b["interval"],b["above"],*mass]
    check(len(results)==5 and len(got)==19 and got.keys()==expected.keys(), "control inventory")
    for key, actual in got.items():
        tol = 2e-6 if key.startswith("mixed.") else 1e-10
        for x,y in zip(actual,map(float,expected[key].split(",")),strict=True):
            check(type(x) in (float,int) and math.isclose(x,y,abs_tol=tol,rel_tol=tol), (key,x,y))
    return sum(map(len,got.values()))


def tables(results):
    out = {}
    for name, result in results.items():
        cells = {}
        for key,value in result.items():
            if key in ("curve","effects","residuals","predictive"):
                for i,row in enumerate(value):
                    if isinstance(row,dict):
                        for k,v in row.items():
                            cells[f"{key}.{i}.{k}"] = v
                    else:
                        cells[f"{key}.{i}"] = row
            else:
                cells[key] = value
        out[name] = cells
    return out


class Report(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows = {}
        self.field = None
        self.plots = 0

    def handle_starttag(self,tag,attrs):
        check(tag not in ("script","img","iframe","object","link"), "active or external content")
        if tag in ("h2","td"):
            self.field, self.text = tag, ""
            if tag=="td":
                self.key = dict(attrs)["data-key"]
        if tag=="svg":
            self.plots += 1

    def handle_data(self,data):
        if self.field:
            self.text += data

    def handle_endtag(self,tag):
        if tag==self.field:
            if tag=="h2":
                self.name=self.text
                check(self.name not in self.rows, "duplicate section")
                self.rows[self.name]={}
            else:
                check(self.key not in self.rows[self.name],"duplicate cell")
                try:
                    value=json.loads(self.text)
                except ValueError:
                    value=self.text
                self.rows[self.name][self.key]=value
            self.field=None


def check_report(html, results):
    report=Report()
    report.feed(html)
    report.close()
    check(report.rows==tables(results) and report.plots==4,"report disagrees with JSON")


def replay(exe, save):
    root=Path(__file__).parent
    doc=json.loads((root/"deployment.json").read_bytes())
    ref=root/"models-reference.txt"
    if not ref.exists():
        ref=root/"reference.txt"
    check(subprocess.check_output([exe,"--version"],text=True).strip()=="jmax 0.1.26","release")
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/"sample.json"
        def run(analyses,html=False,valid=True):
            path.write_text(json.dumps(dict(doc,analyses=analyses)))
            r=subprocess.run([exe,"infer",path,*(["--html"] if html else [])],capture_output=True,timeout=30)
            if valid:
                check(r.returncode==0,r.stderr)
                if html:
                    return r.stdout.decode("utf-8")
                data=json.loads(r.stdout)
                check(data["schema"]=="jmax.inference.result.v1","result schema")
                return data["results"]
            check(r.returncode!=0 and not r.stdout and r.stderr,"invalid batch emitted data")

        a=doc["analyses"]
        for name,changes in [
            ("outages",dict(time=[1])), ("outages",dict(event=[2]*12)), ("outages",dict(time=[-1]*12)),
            ("power",dict(group=["one"]*23)), ("power",dict(x=[0]*23)), ("power",dict(y=[1]*23)),
            ("power",dict(group=list(map(str,range(23))))), ("power",dict(x=[1])),
            ("transmissions_1",dict(successes=41)), ("transmissions_1",dict(prior=[1,0])),
            ("transmissions_1",dict(threshold=1.5)), ("transmissions_1",dict(future=10001))
        ]:
            for html in (True,False):
                run({**a,name:dict(a[name],**changes)},html,False)
        escaped=run({"<script>&":dict(a["power"],group=["<img>" if k=="A" else k for k in a["power"]["group"]])}, True)
        check("&lt;script&gt;&amp;" in escaped and "&lt;img&gt;" in escaped and "<script>" not in escaped and "<img>" not in escaped,"unescaped labels")
        edge=run({"c":dict(method="kaplan_meier",time=[3,1],event=[0,0]),
                  "z":dict(method="random_intercept",x=[0,1,2]*2,y=[1,1,3]*2,group=list("AAABBB"))})
        check(edge["c"]["median"]=="not reached" and edge["z"]["boundary"] is True,"boundary cases")
        results=run(a)
        count=validate(results,ref.read_text())
        html=run(a,True)
        check_report(html,results)
        check(html==run(a,True),"nonrepeatable report")
        binary=digest(exe.read_bytes())
        if save:
            Path("report.html").write_bytes(html.encode())
            Path("models-results.json").write_text(json.dumps(dict(version="0.1.26",binary=binary,
                report=digest(html.encode()),results=results),sort_keys=True,indent=2)+"\n")
        print(f"PASS 19 R controls, {count} values, HTML tables, 24 rejections and recovery",binary)


if __name__=="__main__":
    replay(Path(sys.argv[1]).resolve(),sys.argv[2:]==["--save"])

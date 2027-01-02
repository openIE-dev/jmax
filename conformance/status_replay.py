"""Validate signed rc.24 coverage without crediting missing or displaced windows."""
import math
from statistics import median
import subprocess

ID = "latency-rc24"
PIN = "4fa22bbf76dbfdc917c49d7ae62f11b01396fd46f7ff6bc3b0374732dd97bf44"


def check(base, load, digest):
    return validate_study(base, load, digest, ID, PIN, "Status", "stream-rc23", (15, 2))


def validate_study(base, load, digest, study_id, pin, label, prior, miss_counts, pins=None):
    def require(result, name):
        if not result:
            raise ValueError(label + " study " + name)
    path = base/"evidence"/study_id
    source = base.parent/"examples/conformance"/study_id
    manifest = path/"manifest.json"
    require(digest(manifest)==pin, "manifest")
    evidence = load(manifest)
    for folder, section in ((path, "files"), (source, "sources")):
        for name, expected in evidence[section].items():
            item = folder/name
            require(item.is_file() and digest(item)==expected, name)
    verify = subprocess.run(["ssh-keygen","-Y","verify","-f",path.parent/"notebook-rc2/allowed_signers",
                             "-I","jmax-build","-n","jmax-build","-s",str(manifest)+".sig"],
                            input=manifest.read_bytes(),capture_output=True,timeout=10)
    require(verify.returncode==0,"signature")
    old = path.parent/prior
    previous = load(old/"totals.json")["worker"]
    data = load(path/"windows.json")
    require(set(data["summary"])=={"tier0","tier2"} and len(data["records"])==1296,"coverage")
    for level, misses in zip(("tier0","tier2"), miss_counts):
        expected = {(level,key,*row["window"]):row["ratio"]
                    for key,panel in previous[level].items() for row in panel["windows"]}
        counts = dict(passed=0,default=0,cleared=0,repeated=0,new=0,pending=0,prior_pending=0)
        scores = {}
        require(len(expected)==648 and sum(x>1.30 for x in expected.values())==misses,"prior")
        for row in data["records"]:
            position = tuple(row["location"])
            if position[0]!=level:
                continue
            require(position in expected and expected.pop(position)==row["before"],"identity")
            _,study,host,cycle,task,w=position
            stem=f"{host}/{level}/{study}{cycle-1}"
            scorefile=stem+".score.json"
            old_fail=row["before"]>1.30
            if scorefile not in evidence["files"]:
                require(set(row)=={"before","location"} and stem+".json.gz" not in evidence["files"],"pending")
                counts["pending"]+=1
                counts["prior_pending"]+=old_fail
                continue
            require(stem+".json.gz" in evidence["files"],"raw packet")
            if scorefile not in scores:
                scores[scorefile]=load(path/scorefile)
            values=scores[scorefile][task]
            require(row["ratio"]==values["shared"]["ratios"][w-1] and
                    row["plain"]==values["plain"]["ratios"][w-1],"paired scores")
            passed=row["ratio"]<=1.30
            pairs=row["pairs"]
            require(len(pairs)==11 and all(len(pair)==2 and all(type(ns) is int and ns>0 for ns in pair)
                        for pair in pairs),"ordered p95 pairs")
            ratios=[b/a for a,b in pairs]
            require(row["ratio"]==median(ratios) and row["votes"]==sum(r<=1.30 for r in ratios)
                    and (row["votes"]>=6)==passed,"majority")
            for i,mode in enumerate(("pinned","shared")):
                require(row["times"][mode]["tail"]==median(pair[i] for pair in pairs),"paired tails")
            counts["passed"]+=passed
            counts["default"]+=row["plain"]<=1.30
            counts["cleared"]+=old_fail and passed
            counts["repeated"]+=old_fail and not passed
            counts["new"]+=not old_fail and not passed
        counts["qualified"]=counts["passed"]==648
        require(not expected and counts==data["summary"][level],"window totals")
    if not any(r["pending"] for r in data["summary"].values()):
        panels=load(path/"totals.json")["worker"]
        changes=load(path/"changes.json")["summary"]
        for level,counts in data["summary"].items():
            require(all(changes[level][k]==counts[k] for k in ("passed","cleared","repeated","new")),
                    "transition summary")
            require(sum(g["passed"] for g in panels[level].values())==counts["passed"],"study groups")
    environment=load(path/"environment.json")
    completed={host for host in ("linux","linux2")
               if all("ratio" in r for r in data["records"] if r["location"][2]==host)}
    require(set(environment)==completed,"finished host records")
    for host,entry in environment.items():
        cpu=entry["cpu"]
        require(cpu["of_cores"]=={"linux":16,"linux2":32}[host] and cpu["readings"]>0
                and 0<=cpu["others_median_cores"]<=cpu["others_most_cores"]<=cpu["of_cores"]
                and entry["end"]>entry["start"] and entry["seconds"]>0,"contention observations")
    if study_id == ID:
        arm_pin = load(old/"status24/arm64-native.json")["sha256"]
        controls = old/"status24"
        rf = old/"arm64/rf-study.json"
        version = "0.1.34-rc.24"
        win_pin = "edf5b9c30a7801bc4bce7839e351ef498cab731238d10232fba600ca39b6e9ea"
    else:
        arm_pin, win_pin = pins
        controls = old/"arm64"
        rf = controls/"rf.json"
        version = "0.1.34-rc.25"
    arm=load(path/"arm64/native-report.json")
    require(arm["binary"]==arm_pin and
            arm["answers"]==load(controls/"native-report.json")["answers"],"numeric controls")
    require(load(path/"arm64/integrals.json")["results"]==load(controls/"integrals.json")["results"],
            "integrals")
    for name,key,n in (("marker","reference",11),("science","expected",7)):
        test=load(path/f"arm64/{name}.json")
        require(test["engine"]==arm["binary"] and len(test["observed"])==len(test[key])==n
                and all(math.isclose(x,y,abs_tol=1e-9,rel_tol=1e-9)
                        for x,y in zip(test["observed"],test[key])),"control "+name)
    require(load(path/"arm64/rf.json")==load(rf),"RF simulation")
    limits=load(path/"arm64/limits.json")
    require(limits["grant_test"]==digest(source.parent/"isolation-v1/grants.py"),"grant suite")
    require(limits["grants"]==dict(default_denied=6,export_json=True,native=arm["binary"],
            private_markers=3,recovery=True,scoped_denied=5,startup_denied=3,tools=["export","stats"]),
            "grant scope and recovery")
    require(limits["cases"]==["negative","fractional","length","product","compute","result","nesting","operators"]
            and limits["recovered"]==dict(cli=8,mcp=8,session=8) and limits["source_bytes"]==1500001
            and limits["session_preserved"] is True,"limits and recovery")
    win=load(path/"windows/native-report.json")
    limits=load(path/"windows/windows-limits.json")
    require(win["system"]=="Windows" and win["machine"]=="amd64" and win["version"]==version
            and win["binary"]==win_pin
            and win["answers"]==arm["answers"],"Windows numerical replay")
    cases=load(source.parent/"release-rc13/entry_cases.json")
    require(limits["binary"]==win["binary"] and limits["denied"]==2 and limits["recovered"]==42
            and len(cases)==100 and limits["cases"]=={key:dict(WORK_LIMIT=78,DEPTH_LIMIT=79,HEAP_BYTES=80)
                                                       for key in cases},"Windows refusals")
    grid=load(path/"reference-grid.json")
    require(set(grid)=={"matlab","octave","julia","r"},"four retained exports")
    for engine, comparison in grid.items():
        raw=path.parent/"session-rc15/studies"/(engine+".txt")
        require(comparison["sha256"]==digest(raw) and comparison["version"]==raw.read_text().splitlines()[0],
                "reference version")
        differences=comparison["absolute_errors"]
        platforms={"windows-x86-64","linux-arm64","linux-x86-64","notebook-390","notebook-1280","studio-390","studio-1280"}
        if pins is not None:
            platforms.add("mac-arm64")
        require(set(differences)==platforms
                and all(row.keys()==arm["answers"].keys() and all(type(x) in (float,int) and math.isfinite(x)
                       and x>=0 for x in row.values()) for row in differences.values()),"reference coverage")
    runs=load(path/"worker-results.json")["runs"]
    require(len(runs)==4 and {(r["width"],r["tool"]) for r in runs}
            =={(w,t) for w in (390,1280) for t in ("studio","notebook")}
            and all(r["fresh"] and r["refusals"]==2 and not r["unsupported"]
                    and set(r["records"])==set(arm["answers"]) for r in runs),"web checks")
    return evidence["tested"]

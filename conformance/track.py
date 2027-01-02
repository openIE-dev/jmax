"""Generate the versioned engineering scorecard from reviewed release evidence."""
import csv
import hashlib
import io
import json
from pathlib import Path
import sys

BASE = Path(__file__).resolve().parent
REPO = "https://github.com/openIE-dev/jmax"
STAGES = ["Foundations", "Scientific workflows", "Extension and scale", "Customer studies", "Independent acceptance"]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def load(path):
    def unique(items):
        obj = dict(items)
        require(len(obj) == len(items), f"Duplicate key in {path}")
        return obj
    return json.loads(path.read_text(), object_pairs_hook=unique)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_proof(record, version):
    def sha(text):
        return hashlib.sha256(text.encode()).hexdigest()

    require(record["jmax"] == "jmax " + version and record["lean"].startswith("Lean (version ")
            and "commit " in record["lean"] and record["flags"] == ["-DwarningAsError=true"],
            "Proof toolchain mismatch")
    rows = record["claims"]
    require(len({r["input"] for r in rows}) == len(rows), "Repeated claim")
    for verdict in ("verified", "counterexample"):
        require(sum(r["verdict"] == verdict for r in rows) >= 6, "Incomplete proof corpus")
    for r in rows:
        require(r["input_sha256"] == sha(r["input"]) and r["source_sha256"] == sha(r["source"])
                and r["source"] == f'import Std\n{r["theorem"]} := by first | rfl | grind\n#print axioms jmax_claim\n',
                "Proof source mismatch")
        witness = r["witness"]
        if r["verdict"] == "verified":
            require(r["cli_status"] == "verified" and r["cli_exit"] == r["lean_exit"] == 0
                    and witness is None and isinstance(r["axioms"], list)
                    and set(r["axioms"]) <= {"propext", "Classical.choice", "Quot.sound"}
                    and sha(r["lean_diagnostics"]) == r["lean_output_sha256"], "Invalid Lean acceptance")
        else:
            require(r["verdict"] == "counterexample" and r["cli_status"] == "not_run"
                    and r["cli_exit"] == r["lean_exit"] == 1 and r["axioms"] is None
                    and witness and witness["lhs"] != witness["rhs"]
                    and witness["assignment"].keys() == r["bindings"].keys(), "Invalid counterexample")


def validate_runtime(lines, rust):
    require(lines[0].endswith(rust), "Wrong proof revision")
    seen = set()
    for line in lines:
        if "depends on axioms:" not in line:
            continue
        name, axioms = line.split(" depends on axioms: ")
        require(name not in seen, "Duplicate theorem")
        seen.add(name)
        require(axioms in ("[propext]", "[propext, Quot.sound]",
                           "[propext, Classical.choice, Quot.sound]"), "Unreviewed axiom")
    require(len(seen) >= 144, "Missing theorem reports")


def validate_linux(evidence, version):
    for arch in ("amd64", "arm64"):
        packages = [line.split()[-1] for line in evidence["rev-arm.log"]
                    if line.endswith("_" + arch + ".deb")]
        require(len(packages) == 1, "Missing or ambiguous package name")
        name = packages[0]
        release = name.removeprefix("jmax_").removesuffix("_" + arch + ".deb")
        require(release == version or release.startswith(version + "-"), "Wrong package release")
        log = evidence["deb-" + arch + ".log"]
        notice = ("PASS notices installed and 0.1.9 executable preserved" if version == "0.1.9"
                  else f"PASS notices installed and {version} executable matches archive")
        require(log.count(notice) == 4,
                "Missing license or payload verification")
        require(sum(line.split() == ["Replayed", "sum", "10"] for line in log) == 4,
                "Missing replay")
        hashes = []
        for file in ("rev-arm.log", "rev-fw1.log", "download-revision.log", "deb-" + arch + ".log"):
            matches = [line for line in evidence[file] if line.endswith("  " + name)]
            require(len(matches) == 1, "Missing package digest")
            hashes.append(matches[0])
        require(len(set(hashes)) == 1, "Build, download and installed package disagree")


def validate_regression(evidence, binary, key):
    """Require each reference combination once and bound every scaled difference."""
    if key == "F02":
        log = evidence["lm.log"]
        expected = set()
        for level in (0.9,0.95,0.99):
            expected.add(f"PASS y ~ x baseline=- level={level} df=14")
            for baseline in ("east","north"):
                for terms, df in (("site + x",11), ("x * site",9), ("site + x + x:site",9)):
                    expected.add(f"PASS y ~ {terms} baseline={baseline} level={level} df={df}")
        limit = 1e-9
    else:
        log = evidence["glm-release.log"]
        expected = {f"PASS {family} offset={enabled} df=19 values=75"
                    for family in ("binomial","poisson") for enabled in (False,True)}
        limit = 1e-6
    require(log[0] == "JMax SHA256 " + binary, "Wrong regression executable")
    require(log[1].startswith("R version 4.5.2 "), "Unreviewed reference version")
    for line in log[2:-1]:
        label, separator, error = line.partition(" error=")
        require(separator and label in expected, "Duplicate or unreviewed fit")
        expected.remove(label)
        require(0 <= float(error) < limit, "Regression error exceeds tolerance")
    require(not expected, "Missing model fits")


def validate_solver(evidence, binary, key):
    log = evidence["ivp.log" if key == "D02" else "constrained.log"]
    require(log[0] == "JMax SHA256 " + binary, "Wrong solver executable")
    if key == "D02":
        for name, rate, count in (("rk45",1,21),("rosenbrock",1000,22)):
            for rtol in (1e-5, 1e-8):
                prefix = f"PASS {name} rate={rate} rtol={rtol} dense={count} max_abs="
                rows = [line[len(prefix):] for line in log if line.startswith(prefix)]
                require(len(rows) == 1 and 0 <= float(rows[0]) < 25*rtol, "Dense replay out of tolerance")
    else:
        for seed in (13, 29, 101, 502):
            for point in ("(3,4)", "(0.2,0.3)"):
                prefix = f"PASS seed={seed} target={point} residual="
                rows = [line[len(prefix):] for line in log if line.startswith(prefix)]
                require(len(rows) == 1, "Missing or duplicate projection")
                violation, stationarity = map(float, rows[0].split(" stationarity="))
                require(0 <= violation <= 1e-8 and 0 <= stationarity <= 1e-5,
                        "Projection residual out of tolerance")


def validate_boundaries(lines, binary):
    """Recompute scaled errors and check the released binary and all control cases."""
    from collections import Counter
    from decimal import Decimal, localcontext
    require(lines[0] == f"JMax {binary} mpmath 1.3.0 digits 80", "Boundary payload mismatch")
    accepted, rejected, seen = Counter(), Counter(), set()
    with localcontext() as ctx:
        ctx.prec = 80
        for line in lines:
            if not line.startswith(("CHECK ", "REJECT ")):
                continue
            kind, payload = line.split(" ", 1)
            item = json.loads(payload)
            args = item["args"]
            cmd = args[0]
            case = (tuple(args), item.get("input"))
            require(case not in seen, "Duplicate boundary case")
            seen.add(case)
            if kind == "REJECT":
                require(item["status"] == 2 and item["error"] and "value" not in item,
                        "Expected a diagnostic and no numerical result")
                rejected[cmd] += 1
                continue
            expected, actual = Decimal(item["reference"]), Decimal(item["value"])
            tol = 1e-10 if cmd == "quad" and "--tol" in args else 5e-12
            require(actual.is_finite() and expected.is_finite() and item["tolerance"] == tol,
                    "Invalid boundary measurement or tolerance")
            error = float(abs(actual - expected) / max(1, abs(expected)))
            require(error <= tol and abs(error - item["scaled"]) <= 1e-30,
                    "Boundary result outside tolerance or inconsistent error")
            accepted[cmd] += 1
    require(accepted == dict(quad=8, interp=28, scalar=27, root=6)
            and rejected == dict(quad=8, interp=14, scalar=17, root=6), "Incomplete boundary suite")


def validate_mesh(lines, meta, binary):
    import math
    require(lines[0] == "JMax SHA256 " + binary, "Wrong mesh executable")
    for label, name in (("Notebook", "convergence.jmnb"), ("Shared", "shared.jmnb"),
                        ("Reference", "check.py"), ("Generator", "generate.py")):
        require(label+" SHA256 "+meta["files"]["mesh-"+name] in lines, "Mesh input mismatch")
    grids = {}
    for line in lines:
        if line.startswith("GRID "):
            _, mode, problem, n, error, residual, order = line.split()
            key = mode, problem, int(n)
            require(key not in grids, "Duplicate grid")
            grids[key] = float(error), float(residual), order
    require(len(grids) == 24, "Incomplete refinement")
    for mode in ("fresh", "incremental"):
        for problem, limit in (("heat", 0.006), ("wave", 0.001), ("flow", 0.0002)):
            prev = None
            for size in (4, 8, 16, 32):
                row = grids.get((mode, problem, size))
                require(row is not None, "Missing grid")
                error, residual, order = row
                require(math.isfinite(error) and error > 0 and 0 <= residual < 1e-9,
                        "Invalid mesh error or equation residual")
                if prev is not None:
                    rate = math.log2(prev / error)
                    require(1.9 < rate < 2.2 and abs(rate - float(order)) < 1e-12, "Wrong mesh order")
                else:
                    require(order == "None", "No prior grid for first order")
                prev = error
            require(prev < limit, "Mesh error exceeds limit")
        for check in ("12 grids, 24 endpoints, 9 orders and altered endpoint rejected",
                      "15 shared cells, 12 matching fields and 9 recomputed orders"):
            require(lines.count(f"PASS {mode} {check}") == 1, "Incomplete mesh checks")


def validate_performance(evidence, meta):
    """Recompute every expected answer and package delta on each machine."""
    binary = evidence["payload.log"][0].split()[0]
    for name in ("frame-a", "frame-b"):
        report = json.loads("\n".join(evidence[name+".json"]))
        machine = report["machine"]
        require(machine["host"]==name and machine["sha256"]==binary and
                machine["version"]=="jmax "+meta["version"], "Performance payload mismatch")
        require(machine["arch"]=="x86_64" and machine["cpu"]==8 and
                machine["counter"]=="/sys/class/powercap/intel-rapl:0/energy_uj" and
                all(machine[k] for k in ("model","kernel","governor","os","utc","python")),
                "Missing benchmark conditions")
        cold = report["cold_ns"]
        peak = report["hwm_kib"]
        require(len(cold)==9 and all(type(x) is int and x>0 for x in cold), "Invalid cold sample")
        require(len(peak)==10 and all(type(x) is int and x>0 for x in peak)
                and max(peak)==report["peak_rss_kib"], "Wrong peak resident memory")
        limit = machine["range_uj"]
        require(type(limit) is int and limit>0 and len(report["warm"])==5, "Missing batch")
        n = 10000
        for block in report["warm"]:
            start, end = block["start_uj"],block["end_uj"]
            require(all(type(x) is int and 0<=x<=limit for x in (start,end))
                    and 0<(end-start)%limit, "Missing package energy")
            require(len(block["requests"])==64, "Incomplete batch")
            total = 0
            for count, answer, ns in block["requests"]:
                require(count==n and answer==n*(n+1)//2 and type(ns) is int and ns>0,
                        "Incorrect timed result")
                total += ns
                n += 1
            require(total<=block["elapsed_ns"]<30000000000, "Invalid batch timing")


def validate_modem(log, meta, binary):
    import math
    require(log[:5] == [
        "JMax SHA256 "+binary,
        "Notebook SHA256 "+meta["files"]["modem.jmnb"],
        "Reference SHA256 "+meta["files"]["modem-check.py"],
        "Generator SHA256 "+meta["files"]["modem-generate.py"],
        "NumPy 2.5.5",
    ] and "Web revision "+meta["web"] in log, "Wrong receiver inputs")
    cases = [(411,2,0,101,0,0,.2683402499726167),
             (928,5,1.1,106,0,0,.5455877974749849),
             (101,7,-1.3,109,6,0,.6244953734624772),
             (770,0,2.2,113,27,2,1.698157956977785)]
    prior = []
    for mode in ("fresh", "incremental"):
        frames = [list(map(float,line.split()[2:])) for line in log
                  if line.startswith("FRAME "+mode+" ")]
        require(len(frames)==len(cases), "Missing receiver frame")
        for row,(seed,delay,angle,loss,raw,errors,evm) in zip(frames,cases):
            require(len(row)==15 and all(map(math.isfinite,row))
                    and row[:4]==[seed,delay,angle,loss], "Wrong channel parameters")
            expected = [delay,112-loss,raw/288,errors/96,evm]
            require(all(abs(a-b)<1e-9 for a,b in zip(row[4:14],expected*2))
                    and 0<=row[-1]<1e-9, "Receiver results outside tolerance")
        require(not prior or frames==prior, "Receiver replay changed")
        prior=frames
    diffs = [float(s.split()[-1]) for s in log if s.startswith("Largest browser difference ")]
    require(len(diffs)==2 and all(0<=x<1e-6 for x in diffs), "Browser receiver mismatch")


def validate_filters(log, meta, binary):
    import math
    require(log[:4] == ["JMax SHA256 "+binary,
                       "Notebook SHA256 "+meta["files"]["filters.jmnb"],
                       "Reference SHA256 "+meta["files"]["filters-check.py"],
                       "SciPy 1.18.1 NumPy 2.5.5"], "Wrong signal inputs")
    require("Web revision "+meta["web"] in log, "Wrong filter web revision")
    sizes = {
        "fir": dict(win=18, taps=18, hz=65, mag=65, phase=65, bdelay=65),
        "iir": dict(num=3, den=3, hz=65, mag=65, phase=65, delay=65),
        "psd": dict(samples=64, hannwin=64, hz=33, density=33),
        "rate": dict(samples=64, taps=18, up=190, filtered=207, output=104, seconds=104),
    }
    fresh = {}
    for mode in ("fresh", "incremental"):
        data = {}
        for name, fields in sizes.items():
            for field, count in fields.items():
                tag = f"VECTOR {mode} {name} {field} "
                matches = [s[len(tag):].split() for s in log if s.startswith(tag)]
                require(len(matches)==1 and len(matches[0])==4, "Missing or duplicate signal vector")
                n, error, a, b = matches[0]
                left, right = json.loads(a), json.loads(b)
                require(int(n)==len(left)==len(right)==count, "Signal vector length")
                require(all(math.isfinite(x) for x in left+right), "Nonfinite signal value")
                differences = [x-y for x,y in zip(left,right)]
                if field=="phase":
                    differences = [math.remainder(x, 2*math.pi) for x in differences]
                worst = max(map(abs, differences))
                require(worst<1e-8 and 0<=float(error)<1e-8
                        and abs(worst-float(error))<1e-14, "Signal reference mismatch")
                data[name,field] = (left,right)
            prefix = f"OUTPUT {mode} {name} "
            plots = [s[len(prefix):].split() for s in log if s.startswith(prefix)]
            require(len(plots)==1 and len(plots[0])==3
                    and all(0<=float(x)<1e-8 for x in plots[0]), "Signal chart or result error")
        require(data["rate","taps"]==data["fir","taps"]
                and data["psd","samples"]==data["rate","samples"]
                and data["rate","filtered"][0][::2]==data["rate","output"][0],
                "Inconsistent resampling chain")
        require(not fresh or fresh==data, "Signal replay changed")
        fresh = data


def validate_replay(evidence, meta, key):
    """Match the tested Linux executable to the downloaded archive and receipt."""
    rows = evidence["payload.log"]
    binary = rows[0].split()[0]
    archive = f'jmax-{meta["version"]}-x86_64-unknown-linux-gnu.tar.gz'
    require(len(binary) == 64 and rows[0] == binary + "  jmax"
            and rows[1].endswith("  " + archive)
            and rows[1] in evidence["download-revision.log"], "Wrong release payload")
    if key == "N03":
        validate_modem(evidence["modem.log"],meta,binary)
        return
    if key == "N02":
        validate_filters(evidence["filters.log"],meta,binary)
        return
    if key == "D05":
        validate_mesh(evidence["mesh-x64.log"], meta, binary)
        arm = evidence["arm-payload.log"]
        require(arm[1].endswith(f'  jmax-{meta["version"]}-aarch64-unknown-linux-gnu.tar.gz')
                and arm[1] in evidence["download-revision.log"], "Wrong ARM archive")
        validate_mesh(evidence["mesh-arm.log"], meta, arm[0].split()[0])
        return
    if key == "D03":
        validate_boundaries(evidence["boundary.log"], binary)
        return
    if key == "P02":
        log = evidence["solar.log"]
        require(log[0] == "JMax SHA256 " + binary and "Web revision " + meta["web"] in log,
                "Solar replay revision mismatch")
        for label, name in [("Notebook","solar.jmnb"),("Reference","solar-check.py"),
                            ("Generator","solar-generate.py")]:
            require(label + " SHA256 " + meta["files"][name] in log, "Solar input mismatch")
        for mode in ("fresh","incremental"):
            errors = [list(map(float,line.split()[3:])) for line in log
                      if line.startswith("PASS solar " + mode + " ")]
            bounds = (1e-8,1e-5,5.1e-7,1e-5,1e-5)
            require(len(errors)==1 and len(errors[0])==len(bounds) and
                    all(0 <= err < limit for err,limit in zip(errors[0],bounds)),
                    "Solar reference outside tolerance")
        budgets = [list(map(float,line.split()[2:])) for line in log if line.startswith("Energy Wh ")]
        require(len(budgets)==2 and budgets[0]==budgets[1] and len(budgets[0])==5 and
                all(0 < term < 200 for term in budgets[0]) and
                abs(budgets[0][0]-sum(budgets[0][1:]))<1e-10, "Solar energy imbalance")
        return
    if key in ("P03", "P04", "P05"):
        log = evidence["energy.log"]
        require(log[0] == "JMax SHA256 " + binary and "Web revision " + meta["web"] in log,
                "Energy replay revision mismatch")
        for label, name in [("Notebook","energy.jmnb"),("Reference","energy-check.py"),
                            ("Generator","energy-generate.py")]:
            require(label + " SHA256 " + meta["files"][name] in log, "Energy input mismatch")
        for mode in ("fresh","incremental"):
            errors = [list(map(float,line.split()[3:])) for line in log
                      if line.startswith("PASS energy " + mode + " ")]
            require(len(errors)==1 and len(errors[0])==4 and
                    all(0 <= err < 1e-8 for err in errors[0]), "Energy replay outside tolerance")
        def values(prefix, size):
            rows = [list(map(float,line.split()[1:])) for line in log if line.startswith(prefix+" ")]
            require(len(rows)==2 and rows[0]==rows[1] and len(rows[0])==size,
                    "Inconsistent energy replay")
            return rows[0]
        if key == "P03":
            outputs = values("Sources",12)
            expected = [0,1600,2534.4,403.2,700,1108.8,576,800,1056,0,6,7.92]
            require(all(abs(a-b)<1e-8 for a,b in zip(outputs,expected)), "Harvester bounds changed")
        if key == "P04":
            require(values("Brownouts",4)==[0,59,22,109], "Outage ledger changed")
        if key == "P05":
            winner = values("Winner",10)
            require(winner[1:8]==[1,17,16,2,2,28,54] and winner[9]==26 and
                    abs(winner[8]-2265.47055759)<1e-8 and abs(winner[0]-0.6093397849)<1e-8 and
                    "PASS impossible service constraint gives no design and no tie" in log,
                    "Winter design selection changed")
        return
    if key in ("N05", "Q01"):
        log = evidence["links.log"]
        require(log[0] == "JMax SHA256 " + binary and "Web revision " + meta["web"] in log,
                "Link study revision mismatch")
        for label, name in [("Notebook","links.jmnb"),("Reference","links-check.py"),
                            ("Generator","links-generate.py")]:
            require(label+" SHA256 "+meta["files"][name] in log, "Link input mismatch")
        for mode in ("fresh","incremental"):
            errors = [list(map(float,s.split()[3:])) for s in log
                      if s.startswith("PASS links "+mode+" ")]
            require(len(errors)==1 and len(errors[0])==2 and all(0<=x<1e-9 for x in errors[0]),
                    "Link comparison outside tolerance")
        def pair(name, n):
            rows = [list(map(float,s.split()[1:])) for s in log if s.startswith(name+" ")]
            require(len(rows)==2 and rows[0]==rows[1] and len(rows[0])==n, "Missing link vector")
            return rows[0]
        if key == "Q01":
            differences = (a-b for a,b in zip(pair("Nominal",8),pair("Stressed",8)))
            require(all(abs(x-y)<1e-9 for x,y in zip(differences,[9,10,5,5,5,25,12,30])),
                    "Path stress mismatch")
        else:
            require(abs(pair("air",5)[3]-1.1)<1e-12, "JANUS duration mismatch")
            for p,b,j,r in zip(*(pair(kind,5) for kind in ("ok","bits","joules","per_j"))):
                require(0<=p<=1 and j>0 and abs(b-16*p)<1e-9 and abs(r-b/j)<1e-9,
                        "Delivered bits or energy mismatch")
        return
    if key == "Q05":
        log = evidence["city.log"]
        require(log[0] == "JMax SHA256 " + binary and "Web revision " + meta["web"] in log,
                "City replay revision mismatch")
        require("Notebook SHA256 " + meta["files"]["city-corridor.jmnb"] in log
                and "Reference SHA256 " + meta["files"]["city-check.py"] in log,
                "City input revision mismatch")
        for mode in ("fresh", "incremental"):
            prefix = "PASS 24 outputs and 16 site margins " + mode + " max_abs "
            errors = [float(line[len(prefix):]) for line in log if line.startswith(prefix)]
            require(len(errors) == 1 and 0 <= errors[0] < 1e-9, "City comparison out of tolerance")
        return
    if key == "Q04":
        receipts = evidence["fleet.log"]
        require(receipts[0] == "JMax SHA256 " + binary and "Web revision " + meta["web"] in receipts,
                "Fleet revision mismatch")
        files = json.loads("\n".join(evidence["fleet.json"]))
        require(len(files) == 17, "Incomplete fleet bundle")
        for name, source in files.items():
            signature = hashlib.sha256(source.encode()).hexdigest()
            require(receipts.count(signature+" "+name) == 1, "Fleet digest mismatch")
        for phase, margins in (("paused",[1900,-8100,5500,14200]), ("reported",[1900,0,900]),
                               ("recovery-required",[1900,1900,5500,14200])):
            telemetry = json.loads(files[phase+".json"])
            require(telemetry["schema"] == "liquid.fleet-replay.v1" and telemetry["scenario"] == "simulated"
                    and [telemetry[k+"_unit"] for k in ("energy","power","time")] == ["mWh","mW","min"],
                    "Wrong fleet schema or units")
            events = telemetry["reports"]
            require(len(events) == len(margins), "Incomplete fleet replay")
            for i, (event, expected) in enumerate(zip(events,margins), 1):
                config = json.loads(files[f"{phase}-{i}.mission.json"])
                power = config["modes"][0]["load_mw"]
                require(config["schema"] == "liquid.mission.v1" and event["sequence"] == i
                        and config["name"] == f'{event["node"]}-v{event["version"]}'
                        and config["state"]["local_receiver"] == event["receiver"]
                        and config["state"]["reading"]["remaining_mwh"] == event["remaining"]
                        and event["remaining"]-config["reserve_mwh"]
                        -(power*config["duration_minutes"]+59)//60 == expected, "Fleet telemetry mismatch")
            notebook = json.loads(files[phase+".jmnb"])
            require(notebook["schema"] == "jmax.notebook.v1"
                    and phase in notebook["cells"][-1]["source"], "Wrong fleet notebook")
        return
    if key == "Q03":
        log = evidence["marker.log"]
        require(log[0] == "JMax SHA256 " + binary and "Web revision " + meta["web"] in log,
                "Wrong marker replay revision")
        for name, size in (("bom", 8), ("inspection", 6), ("installation", 11)):
            table = list(csv.DictReader(evidence[f"marker-{name}.csv"]))
            require(len(table) == size, "Missing marker rows")
            if name == "bom":
                require(len({r["id"] for r in table}) == size and
                        all(float(r["primary"]) == float(r["spare"]) == 1 and float(r["total"]) == 2
                            for r in table), "Incomplete primary or spare")
            if name == "inspection":
                require(all(r["primary_mm"] == r["spare_mm"] == "" for r in table),
                        "Pending inspection cannot contain field readings")
            if name == "installation":
                require(all(r["status"] == "pending" and r["evidence"] == "" for r in table),
                        "Pending installation cannot claim observations")
            for width in (390, 1350):
                require(log.count(f"PASS matching browser and native {name} {width} {size} rows") == 1,
                        "Missing marker CSV comparison")
        for file in ("bom.csv","inspection.csv","installation.csv","marker.jmnb","reference.json","study.py","test_study.py"):
            require(meta["files"]["marker-"+file]+"  "+file in log, "Marker replay inputs or exports changed")
        return
    if key in ("F02", "F03"):
        return validate_regression(evidence, binary, key)
    if key in ("D02", "D04"):
        return validate_solver(evidence, binary, key)
    if key == "C03":
        log = evidence["complex.log"]
        require(log[0] == "JMax SHA256 " + binary, "Wrong matrix executable")
        entries = [line.split() for line in log if line.startswith("PASS ") and len(line.split()) == 4]
        require([int(entry[1]) for entry in entries] == list(range(1,25))
                and [sum(entry[2] == op for entry in entries) for op in ("eigh","qr","lstsq")] == [5,6,13],
                "Incomplete comparison corpus")
        require(0 <= float(log[-1].split()[-3]) <= 1e-10, "Matrix error exceeds tolerance")
        return
    log = evidence["offline.log"]
    proof = json.loads("\n".join(evidence["proof.json"]))
    validate_proof(proof, meta["version"])
    require(proof["binary_sha256"] == binary and rows[0] in log, "Wrong verifier executable")
    require(meta["files"]["proof.json"] + "  proof.json" in log, "Offline proof bundle differs")
    require(meta["files"]["check-lean.py"] + "  check-lean.py" in log, "Wrong proof corpus")
    require(sum(f"Verifier timeout test exit 2 after {n}s" in log for n in range(29,34)) == 1,
            "Missing timeout within the deadline")


def validate_iq(evidence, meta):
    """Recompute each p95 and all signed bins independently of Studio."""
    import cmath
    import math

    web = meta["web"]
    tag = web[:12]
    name = f"iq-{tag}.json"
    require(name in evidence, "Missing I/Q receipt")
    record = json.loads("\n".join(evidence[name]))
    rust = meta.get("iq_rust", "")
    require(len(rust) == 40 and all(c in "0123456789abcdef" for c in rust)
            and record["rust"] == rust and record["web"] == web, "Wrong I/Q revision")
    require(f'PASS {record["wasm"]} https://charlot-lang.dev/wasm/jmax_wasm_bg.wasm'
            in evidence[f"site-{tag}.log"], "Different deployed I/Q kernel")
    compiled = evidence.get(f"iq-rust-{tag}.log", [])
    require(compiled[:2] == ["Rust " + rust, "Web revision " + web]
            and record["wasm"] + "  public/wasm/jmax_wasm_bg.wasm" in compiled,
            "Mismatched I/Q compiler receipt")
    require(record["calibration"] == [4, -3, 0.02, 0.012, 10] and record["rate_hz"] == 4096
            and record["budget_ms"] == 120, "Changed I/Q reference")
    require(set(record["runs"]) == {"web", "live"}, "Missing I/Q stage")
    window = [0.5 - 0.5 * math.cos(math.tau*j/255) for j in range(256)]
    expected = []
    for k in range(-128, 128):
        value = sum(w * (0.5 * cmath.exp(1j * (-8-k)*math.tau*j/256)
                         + 0.08 * cmath.exp(1j * (27-k)*math.tau*j/256))
                    for j, w in enumerate(window))
        expected.append(20 * math.log10(max(1e-9, abs(value)/sum(window))))
    for stage in record["runs"].values():
        require(set(stage) == {"390", "1350"}, "Incomplete I/Q widths")
        for run in stage.values():
            bins = run["db"]
            require(len(bins) == 256 and all(abs(x-y) < 1e-5 for x, y in zip(bins, expected)),
                    "I/Q spectrum mismatch")
            for mode in ("demo", "serial", "replay"):
                end, first, epoch = (50, 30, 0) if mode == "demo" else (26, 11, 1700000000000000)
                rows = run[mode]
                require([(i, t) for i, t, ms in rows] ==
                        [(i, epoch+62500*i) for i in range(end) if i not in (first, first+1)],
                        "Missing or reordered I/Q frames")
                times = sorted(ms for i, t, ms in rows)
                require(all(type(ms) in (int, float) and math.isfinite(ms) and ms > 0 for ms in times)
                        and times[math.ceil(0.95*len(times))-1] <= 120, "I/Q display budget exceeded")


def validate_diagram(evidence, meta):
    """Compare independent analytic references at every exported sample."""
    import math

    tag = meta["web"][:12]
    name = f"diagram-{tag}.json"
    require(name in evidence, "Missing diagram receipt")
    item = json.loads("\n".join(evidence[name]))
    rust = meta.get("diagram_rust", "")
    require(len(rust) == 40 and all(c in "0123456789abcdef" for c in rust)
            and item["rust"] == rust and item["web"] == meta["web"], "Wrong diagram revision")
    require(f'PASS {item["wasm"]} https://charlot-lang.dev/wasm/jmax_wasm_bg.wasm'
            in evidence[f"site-{tag}.log"], "Different deployed diagram kernel")
    logs = evidence.get(f"diagram-{tag}.log", [])
    require(logs[:2] == ["Rust " + rust, "Web revision " + meta["web"]]
            and item["wasm"] + "  public/wasm/jmax_wasm_bg.wasm" in logs,
            "Wrong diagram build")
    for width in ("390", "1350"):
        for case in ("solar", "loop", "custom"):
            require(logs.count(f"PASS published model {width} {case}") == 1,
                    "Missing downloaded model replay")
    expected = {
        "solar": ("time_s,b4,b5", 240, 60, lambda t: [(360+98.4*max(0,t-10))/3600, 98.4 if t>=10 else 0]),
        "loop": ("time_s,b5", 200, 10, lambda t: [3-math.exp(-0.8*t)]),
        "custom": ("time_s,b4", 80, 10, lambda t: [(2+0.4*t)/3.6]),
    }
    runs = item["runs"]
    require(set(runs) == {"web", "live"} and runs["web"] == runs["live"],
            "Candidate and live diagrams differ")
    for stage in runs.values():
        require(set(stage) == {"390","1350"}, "Incomplete diagram widths")
        for width, run in stage.items():
            draft = run["draft"]
            require(draft["schema"] == "jmax.diagram.v1" and draft["name"] == "Charge monitor"
                    and draft["duration"] == 10 and draft["steps"] == 80, "Wrong saved diagram")
            layout = [(b["id"], b["kind"], b["unit"], b["value"], b["x"], b["y"]) for b in draft["blocks"]]
            require(layout == [("b1","source","mW",500,26,40), ("b2","gain","W",0.8,224,40),
                               ("b3","integrator","J",2,422,40),
                               ("b4","scope","mWh",0,620,176 if width=="390" else 205)]
                    and draft["blocks"][1]["factor"] == "1", "Wrong diagram layout or values")
            require(draft["wires"] == [{"from":f"b{i}","to":f"b{i+1}","port":"a"} for i in (1,2,3)],
                    "Incorrect diagram wiring")
            for case, (header, steps, duration, solution) in expected.items():
                series = run[case]
                require(series["header"] == header and len(series["data"]) == steps+1,
                        "Incomplete diagram series")
                for i, row in enumerate(series["data"]):
                    t = duration*i/steps
                    target = solution(t)
                    require(len(row) == len(target)+1 and abs(row[0]-t) <= 1e-11
                            and all(abs(y-ref) <= (1e-8 if case=="loop" else 1e-10)
                                    for y,ref in zip(row[1:],target)), f"Incorrect {case} trace")


def validate_hybrid(evidence, meta):
    """Recompute both hybrid trajectories including intermediate transitions."""
    import hashlib
    import re
    from hybrid_reference import validate

    tag = meta["web"][:12]
    name = f"hybrid-{tag}.json"
    require(name in evidence, "Missing hybrid receipt")
    item = json.loads("\n".join(evidence[name]))
    rust = meta.get("hybrid_rust", "")
    require(re.fullmatch("[a-f0-9]{40}", rust) and item["rust"] == rust == meta["diagram_rust"]
            and item["web"] == meta["web"], "Wrong hybrid revision")
    logs = evidence.get(f"hybrid-{tag}.log", [])
    require(logs[:2] == ["Rust " + rust, "Web revision " + meta["web"]], "Wrong hybrid build")
    require(f'PASS {item["wasm"]} https://charlot-lang.dev/wasm/jmax_wasm_bg.wasm'
            in evidence[f"site-{tag}.log"] and item["wasm"] + "  public/wasm/jmax_wasm_bg.wasm" in logs,
            "Different hybrid kernel")
    runs = item["runs"]
    require(set(runs) == {"web", "live"} and runs["web"] == runs["live"], "Hybrid runs differ")
    require(set(runs["live"]) == {"390", "1350"}, "Missing hybrid viewport")
    for width, run in runs["live"].items():
        require(set(run) == {"hybrid", "sampled", "coarse", "diagnostics"} and run["coarse"],
                "Missing coarse events")
        require(run["diagnostics"] == [
            "Algebraic loop: singular or ill-conditioned. Cycle blocks b2, b3. Change a gain or add a state.",
            "Relay chatter at b4 near 0 s. Check instantaneous feedback.",
            "b4: lower threshold must be below upper threshold in SI.",
            "Event budget exceeded (8192). Increase the sample period or reduce stop time.",
        ], "Missing diagnostic")
        require(re.fullmatch(r"Completed · 161 samples · 2 scope\(s\) · RK4 · 3 simultaneous equations · "
                             r"up to ([1-9]|[1-4][0-9]|5[0-6]) bisections", run["hybrid"]["result"])
                and run["sampled"]["result"] == "Completed · 49 samples · 2 scope(s) · RK4",
                "Missing solver statistics")
        for case in ("hybrid", "sampled"):
            data = run[case]
            require(logs.count(f"PASS hybrid export {width} {case}") == 1, "Missing hybrid export")
            validate(case, data["csv"], data["events"], run["coarse"] if case == "hybrid" else None)
            for key, suffix in (("csv", ".csv"), ("events", "-events.csv")):
                sha = hashlib.sha256(data[key].encode()).hexdigest()
                require(f"{sha}  examples/hybrid/{case}{suffix}" in logs, "Different example CSV")


def validate_project(evidence, meta):
    """Check the graphical, model script and native views of the solar station."""
    from project_reference import verify_station, verify_outputs

    tag = meta["web"][:12]
    name = f"project-{tag}.json"
    require(name in evidence, "Missing project receipt")
    item = json.loads("\n".join(evidence[name]))
    logs = evidence.get(f"project-{tag}.log", [])
    rust = meta.get("project_rust", "")
    require(len(rust)==40 and all(ch in "0123456789abcdef" for ch in rust)
            and item["rust"] == rust == meta["diagram_rust"] and item["web"] == meta["web"]
            and logs[:2] == ["Rust "+rust, "Web revision "+meta["web"]], "Wrong project revision")
    for filename, sha in item["engine"].items():
        require(f"PASS {sha} https://charlot-lang.dev/wasm/{filename}" in evidence[f"site-{tag}.log"]
                and f"{sha}  dist/wasm/{filename}" in logs, "Different model engine")
    require(set(item["engine"]) == {"jmax_wasm.js","jmax_wasm_bg.wasm"}, "Missing project engine")
    require("PASS native aarch64 project and script, 4 cases x 241 samples, 2 scopes, 1 switch" in logs,
            "Missing native project replay")
    runs = item["runs"]
    require(set(runs)=={"web","live"} and runs["web"]==runs["live"], "Project runs differ")
    require(set(runs["web"])=={"390","1350"} and runs["web"]["390"]==runs["web"]["1350"],
            "Project viewport mismatch")
    data = runs["live"]["390"]
    verify_station(data["doc"])
    verify_outputs(data)
    digests = {
        "station.jmdp": json.dumps(data["doc"],indent=2,ensure_ascii=False)+"\n",
        "station.jmds": data["script"],
        "engine.json": json.dumps(item["engine"],indent=2)+"\n",
    }
    for case in ("base","pilot","overcast","events","edited"):
        digests[case+".csv"] = data["csv" if case=="overcast" else case]
    for filename, text in digests.items():
        sha = hashlib.sha256(text.encode()).hexdigest()
        require(f"{sha}  examples/project/{filename}" in logs, "Changed project file "+filename)
        if filename.endswith(".csv"):
            case = filename[:-4]
            for stage in ("web","live"):
                if case=="edited":
                    require(logs.count(f"{stage} PASS script edited {sha}")==1, "Missing script edit")
                else:
                    for ext in ("jmdp","jmds"):
                        require(logs.count(f"{stage} PASS script station.{ext} {case} {sha}")==1,
                                "Missing headless comparison")


def validate_controller(evidence, meta):
    """Check both target binaries against an independent rational solution."""
    import re
    from controller_reference import CASES, FILES, validate

    tag = meta["web"][:12]
    name = f"controller-{tag}.json"
    require(name in evidence, "Missing controller receipt")
    item = json.loads("\n".join(evidence[name]))
    logs = evidence.get(f"controller-{tag}.log", [])
    require(item["web"]==meta["web"] and item["rust"]==meta["project_rust"] and
            logs[:2]==["Rust "+item["rust"],"Web revision "+item["web"]], "Stale controller revision")
    require(f'PASS {item["wasm"]} https://charlot-lang.dev/wasm/jmax_wasm_bg.wasm'
            in evidence[f"site-{tag}.log"], "Controller graph kernel mismatch")
    require(set(item["cases"])==set(CASES), "Missing controller scenario")
    for stage,arch in (("sil","x86_64"),("target","aarch64")):
        require(f"{stage} machine Linux {arch}" in logs and f"{stage} host: {arch}-unknown-linux-gnu" in logs,
                "Missing controller architecture")
        require(sum(line.startswith(stage+" test result: ok. 2 passed; 0 failed") for line in logs)==2,
                "Controller fault checks missing")
    for key, files in item["cases"].items():
        require(set(files)==set(FILES)|{"controller.rs","scenario.rs","graph.jmdg"}, "Missing controller output")
        summary = validate(key,files)
        require("production Local "+summary in logs, "Controller results not reproduced")
        for f, text in files.items():
            sha = hashlib.sha256(text.encode()).hexdigest()
            require(f"{sha}  examples/controller/reference/{key}/{f}" in logs, "Changed controller file")
            if f not in ("target.csv","sil.csv"):
                require(f"production {sha} {f}" in logs, "Regenerated controller differs")
        binaries = set()
        for stage in ("sil","target"):
            for f in ("controller.rs","scenario.rs","trace.csv"):
                sha = hashlib.sha256(files[stage+".csv" if f=="trace.csv" else f].encode()).hexdigest()
                require(f"{stage} {sha}  generated/{key}/{f}" in logs, "Controller build differs")
            matches = [line.split()[1] for line in logs if re.fullmatch(
                       stage+r" [0-9a-f]{64}  generated/"+key+"/plant",line)]
            require(len(matches)==1, "Missing target executable hash")
            binaries.update(matches)
        require(len(binaries)==2, "Identical executable across architectures")


def validate_bridge(evidence, meta):
    """Recompute the C, Rust and Python handoff and compare with held-out learning receipts."""
    import re
    from learning_reference import compare
    doc = json.loads('\n'.join(evidence['bridge-0.1.0.json']))
    lines = evidence['bridge-0.1.0.log']
    def sha(text):
        return hashlib.sha256(text.encode()).hexdigest()
    for name in ('rust', 'release'):
        require(doc[name] == meta['bridge_'+name] and re.fullmatch('[a-f0-9]{40}', doc[name]),
                'Different SDK revision')
    require(lines[:4] == ['Rust '+doc['rust'], 'Public '+doc['release'],
                         REPO+'/releases/tag/sdk-v0.1.0', 'sdk-v0.1.0'] and doc['version'] == '0.1.0',
            'Different SDK release')
    targets = {'linux-x86_64':'x86_64', 'linux-aarch64':'aarch64', 'macos-x86_64':'x86_64',
               'macos-aarch64':'arm64', 'windows-x86_64':'AMD64'}
    require(set(doc['assets']) == set(doc['runs']) == targets.keys(), 'Missing SDK platform')
    require(sha(doc['solar'])+'  examples/interop/data/solar.json' in lines, 'Different solar table')
    key, measure, note = json.loads(doc['solar'])
    require(note['values'][:5] == ['A\0B','µV','',None,'⚡'], 'Lost UTF-8 or null')
    groups = {}
    for site, watts in zip(key['values'], measure['values']):
        if site is not None and watts is not None:
            groups[site] = groups.get(site, 0) + watts * 2
    expected = [dict(key, values=list(groups)), dict(measure, name='sum_double_W', values=list(groups.values()))]
    require(list(groups.items()) == [('北',192), ('Sud',60), ('',6)], 'Different solar fixture')
    a = range(1, 7)
    product = [sum(a[3*i+k]*a[2*k+j] for k in range(3)) for i in range(2) for j in range(2)]
    sums = [sum(product[j::2]) + 2*(j+1) for j in range(2)]
    models = json.loads('\n'.join(evidence['learn-'+meta['web'][:12]+'.json']))['native']
    predictions = {m:models[m]['prediction']['predictions'] for m in ('ridge','logistic','kmeans')}
    checksums = ''
    for target, machine in sorted(targets.items()):
        archive = doc['assets'][target]
        windows = target.startswith('windows')
        name = 'jmax-sdk-0.1.0-'+target+('.zip' if windows else '.tar.gz')
        require(archive['file'] == name and all(re.fullmatch('[a-f0-9]{64}', archive[k])
                for k in ('archive','binary')), 'Malformed SDK metadata')
        require(f"ARCHIVE {name} {archive['archive']} {28 if windows else 27} {archive['binary']}" in lines,
                'Different downloaded library')
        checksums += archive['archive']+'  '+name+'\n'
        compare(doc['runs'][target], dict(machine=machine, product=product, sums=sums,
                                           table=expected, predictions=predictions))
        for check in ('C product 22 28 49 64, atomic buffers, stale handles, 4096 cycles',
                      'Rust C input, broadcast 73 96, group 192 60 6, owned errors, thread transfer',
                      'Python 128 threaded copies, nullable UTF-8, 3 models, errors, GC',
                      'Python to C 192 60 6'):
            require(target+' PASS '+check+', 0 live handles' in lines, 'Missing ownership record')
    require('Checksums '+sha(checksums) in lines, 'SDK checksums differ')
    require('linux-x86_64 PASS C ASan UBSan LSan' in lines and
            'linux-x86_64 PASS NumPy independent copies, strides, Fortran order, scalar, empty, 0 live handles'
            in lines, 'Missing sanitizer or NumPy check')
    for case in ('empty_scalar_and_expansion_limits','panics_and_long_diagnostics_have_bounded_caller_owned_results',
                 'release_during_shared_ownership'):
        require(all(stage+' test tests::'+case+' ... ok' in lines for stage in ('check','full')),
                'Missing native SDK regression')


def validate_packages(evidence, meta):
    """Check one signed catalog against five engines and cold Linux restores."""
    import re
    data = json.loads("\n".join(evidence['packages-0.1.0.json']))
    lines = evidence['packages-0.1.0.log']
    targets = ('linux-aarch64', 'linux-x86_64', 'macos-aarch64', 'macos-x86_64', 'windows-x86_64')
    expected = {'panel':'1.0.0', 'inverter':'1.1.0', 'power':'1.1.0'}
    def sha(text):
        return hashlib.sha256(text.encode()).hexdigest()
    def canonical(value):
        return json.dumps(value, ensure_ascii=False, separators=(',', ':'))
    require(data['rust'] == meta['package_rust'] and data['release'] == meta['package_release']
            and all(re.fullmatch('[a-f0-9]{40}', data[k]) for k in ('rust','release'))
            and lines[:2] == ['Rust '+data['rust'], 'Public '+data['release']], 'Wrong package revision')
    require(data['version'] == '0.1.0' and REPO+'/releases/tag/pkg-v0.1.0' in lines, 'Wrong companion')
    require(set(data['assets']) == set(data['runs']) == set(targets), 'Missing platform')
    policy = data['policy']
    key = policy['publishers']['inverter'][0]
    require(re.fullmatch('[a-f0-9]{64}', key) and policy == dict(schema=1,
            publishers={n:[key] for n in expected}, revoked_keys=[], revoked_packages=[]), 'Publisher scope')
    require(f'{sha(key)}  examples/packages/catalog/public.hex' in lines, 'Different publisher')
    require(len(data['registry']) == 9, 'Incomplete signed catalog')
    for file, text in data['registry'].items():
        artifact = json.loads(text)
        manifest = artifact['payload']['manifest']
        require(artifact['key'] == key and re.fullmatch('[a-f0-9]{128}', artifact['signature'])
                and file == f"{manifest['name']}@{manifest['version']}.jmx"
                and f'SIGNATURE {file} {sha(text)}' in lines
                and f'{sha(text)}  examples/packages/catalog/registry/{file}' in lines, 'Unsigned package')
    builds = set()
    checksums = []
    for target in targets:
        asset = data['assets'][target]
        binary = asset['binary']
        builds.add(binary)
        extension = '.zip' if target.startswith('windows') else '.tar.gz'
        filename = 'jmax-pkg-0.1.0-'+target+extension
        require(asset['file'] == filename and f"ARCHIVE {filename} {asset['archive']} 42 {binary}" in lines,
                'Different distributed archive')
        checksums.append(asset['archive']+'  '+filename+'\n')
        trace = [s[len(target)+1:] for s in lines if s.startswith(target+' ')]
        run = data['runs'][target]
        lock, bundle = json.loads(run['lock']), json.loads(run['bundle'])
        lsha, bsha = sha(run['lock']), sha(run['bundle'])
        engine = lock['engine']
        require(engine['target'] == target and engine['version'] == meta['version']
                and f"ENGINE jmax {meta['version']} {engine['sha256']}" in trace
                and any(s.startswith('RUNTIME '+target+' ') and s.endswith(' '+engine['sha256']) for s in lines)
                and f"COMPANION jmax-pkg 0.1.0 {binary}" in trace, 'Different runtime')
        require(lock['schema'] == 1 and bundle['lock'] == lock
                and sha(canonical(bundle['root'])) == lock['root_sha256']
                and set(lock['packages']) == set(bundle['artifacts']) == set(expected), 'Different bundle')
        root = bundle['root']
        require(root['manifest']['dependencies'] == {'inverter':'^1.0','panel':'^1.0'}
                and target in root['manifest']['targets']
                and sha(root['source'])+'  examples/packages/canopy/main.jm' in lines, 'Different project')
        source = ''
        for name in ('power', 'inverter', 'panel'):
            version = expected[name]
            pin = lock['packages'][name]
            item = bundle['artifacts'][name]
            text = data['registry'][f'{name}@{version}.jmx']
            m = item['payload']['manifest']
            require(canonical(item) == text and pin['version'] == version and pin['publisher'] == key
                    and pin['sha256'] == sha(text) and m['targets'] == pin['targets'] == list(targets)
                    and m['jmax'] == pin['jmax'] == '>=0.1.16, <0.2.0'
                    and pin['dependencies'] == m['dependencies'] == ({} if name=='power' else {'power':'^1'}),
                    'Package graph changed')
            source += item['payload']['source']+'\n\n'
        source += root['source']+'\n'
        require(f'verified 3 packages {target} {sha(source)}' in trace
                and f'RESTORED 304.0 {lsha} {bsha}' in trace, 'Restored project mismatch')
        points = [s.split() for s in trace if s.startswith('WATTS ')]
        require([p[1] for p in points] == ['288','304','288','288']
                and points[0] == points[2] == points[3] and points[0][2] != points[1][2],
                'No exact rollback')
        require(sum(s.startswith('published ') for s in trace) == 9, 'Incomplete publication')
        for detail in ('lock dependency conflict','lock incompatible platform','lock incompatible platform or runtime',
                       'run revoked package','bundle revoked package','rollback revoked package',
                       'verify revoked publisher key','run untrusted publisher','lock invalid package signature',
                       'publish destination already exists','lock untrusted publisher','run project changed',
                       'verify lock metadata mismatch','run runtime hash','run package hash mismatch',
                       'restore bundle hash mismatch','restore revoked package','restore restore needs a new directory'):
            require(trace.count('REJECT '+detail) == 1, 'Missing rejection '+detail)
        if target.startswith('linux'):
            arch = target.split('-')[1]
            images = [s.split()[1] for s in trace if re.fullmatch(r'IMAGE [^ ]+ sha256:[a-f0-9]{64}',s)]
            require(images == ['debian:bookworm','debian:trixie']+(['ubuntu:24.04'] if arch=='aarch64' else []),
                    'Missing clean image')
            if arch == 'aarch64':
                require('REJECT debian:bookworm aarch64 GLIBC_2.39 missing, no output' in trace,
                        'Missing unsupported runtime test')
            require(trace.count(f'OFFLINE {arch} lo 4 304.0 {lsha} {bsha}') == 2, 'Offline restore mismatch')
    require(len(builds) == 5 and 'Checksums '+sha(''.join(checksums)) in lines, 'Missing download verification')


def validate_learning(evidence, meta):
    """Reconstruct validation splits and evaluate each fitted model independently."""
    from learning_reference import METHODS, compare, validate

    tag = meta['web'][:12]
    name = f'learn-{tag}.json'
    require(name in evidence, 'No learning runs')
    item = json.loads('\n'.join(evidence[name]))
    log = evidence.get(f'learn-{tag}.log', [])
    rust = meta.get('learn_rust', '')
    require(len(rust) == 40 and all(c in '0123456789abcdef' for c in rust)
            and item['rust'] == rust == meta['project_rust'] and item['web'] == meta['web']
            and log[:2] == ['Rust '+rust, 'Web revision '+meta['web']], 'Wrong learning revision')
    wasm = item['wasm']
    require(f'PASS {wasm} https://charlot-lang.dev/wasm/jmax_wasm_bg.wasm' in evidence[f'site-{tag}.log']
            and f'{wasm}  dist/wasm/jmax_wasm_bg.wasm' in log, 'Different learning engine')
    require(set(item['native']) == set(item['inputs']) == set(METHODS), 'Missing estimator')
    runs = item['runs']
    require(set(runs) == {'web', 'live'} and runs['web'] == runs['live'], 'Learning replay changed')
    require(set(runs['live']) == {'390', '1350'} and all(set(r) == set(METHODS)
            for r in runs['live'].values()), 'Missing learning viewport or method')
    for method in METHODS:
        source = item['inputs'][method]
        sha = hashlib.sha256(source.encode()).hexdigest()
        require(f'{sha}  examples/learning/{method}.json' in log, 'Different training input')
        req = json.loads(source)
        require(req['config']['method'] == method, 'Different estimator')
        pattern = f"PASS scikit-learn {method} 90 held-out and 9 final predictions, max absolute error "
        matches = [s[len(pattern):] for s in log if s.startswith(pattern)]
        require(len(matches) == 1 and 0 <= float(matches[0]) <= 1e-9, 'Independent fit differs')
        native = item['native'][method]
        validate(req, native['out'], native['prediction'])
        require(any(line.startswith(f'PASS native {method} repeated fit, named feature order, 5 invalid batches, recovery ')
                    for line in log), 'Native prediction checks missing')
        for stage in ('web', 'live'):
            require(f'{stage} PASS independent {method} 5 folds, 90 held-out rows, 9 predictions' in log
                    and f'{stage} PASS portable {method} native agreement, reversed names, 6 rejections, recovery' in log,
                    'Missing portable model check')
        for data in runs['live'].values():
            report = data[method]
            compare(report['out'], native['out'])
            compare(report['prediction'], native['prediction'])
            problems = report['rejects']
            require(len(problems) == 7 and all(text in msg for text, msg in zip(
                ["exactly", "Missing feature", "exactly", "unique", "Missing or nonnumeric", "width", "Invalid model"],
                problems)), 'Missing shape or schema rejection')


WEB_TESTS = {
    "G03": "Fold-isolated ridge, logistic and clustering, CSV validation and portable models PASS",
    "G04": "Fold-isolated ridge, logistic and clustering, CSV validation and portable models PASS",
    "R04": "Nested subsystem copy, parameter isolation, version restore and script equivalence PASS",
    "R03": "Hybrid crossings, multirate events, algebraic solve and diagnostic recovery PASS",
    "R01": "Typed block diagram, unit errors, scope traces, file and layout recovery PASS",
    "N04": "I/Q serial acquisition, calibration, gap, replay, spectrum and capture recovery PASS",
    "L03": "Source, Markdown, offline HTML and PDF restoration, energy data and figures PASS",
    "M02": "Linked scatter, histogram, cumulative distribution, band and row export PASS",
    "L04": "Jupyter source round-trip, replay, 9 atomic rejections and restore PASS",
}


def validate_web(evidence, meta, key):
    revision = meta["web"]
    require(len(revision) == 40 and all(c in "0123456789abcdef" for c in revision), "Invalid web revision")
    tag = revision[:12]
    for stage in ("web", "live"):
        log = evidence.get(f"{stage}-{tag}.txt", [])
        require(log and log[0] == "Web revision " + revision and log[-1] == "JMax browser PASS",
                "Missing completed browser run for this revision")
        for width in ("390", "1350"):
            require(log.count(WEB_TESTS[key] + " " + width) == 1, "Missing or duplicate viewport run")
    files = evidence.get(f"site-{tag}.log", [])
    require(files and files[0] == "Web revision " + revision, "Missing web receipt")
    urls = set()
    for row in files[1:-1]:
        status, digest, url = row.split()
        require(status == "PASS" and len(digest) == 64 and url.startswith("https://charlot-lang.dev/")
                and url not in urls, "Invalid deployment receipt")
        urls.add(url)
    require({"https://charlot-lang.dev/studio/", "https://charlot-lang.dev/notebook/"} <= urls
            and files[-1] == f"{len(urls)} of {len(urls)} matched", "Deployment incomplete")
    if key == "L03":
        log = evidence.get(f"pdf-{tag}.log", [])
        require(len(log) == 5 and log[0] == "pypdf 6.4.0", "Missing independent PDF validation")
        sources = set()
        for i, width in enumerate(("390", "1350")):
            marker = "Verified PDF text, figure, units, table and source " + width + " "
            require(log[1+i].startswith(marker) and log[1+i] == log[3+i],
                    "PDF candidate and live source differ")
            sources.add(log[1+i][len(marker):])
        require(len(sources) == 1 and len(sources.pop()) == 64, "Inconsistent report sources")
    if key == "L04":
        log = evidence.get(f"nbformat-{tag}.log", [])
        require(len(log) == 5 and log[0] == "nbformat 5.10.4", "Missing independent notebook validation")
        for i, width in enumerate(("390", "1350")):
            marker = "Validated Jupyter 4.5 " + width + " "
            require(log[1+i].startswith(marker) and log[1+i] == log[3+i]
                    and log[1+i][len(marker):] == meta["files"][f"example-{tag}.ipynb"],
                    "Jupyter candidate, live export and published example differ")


def score(base=BASE, snapshot=None):
    plan = load(base / "scope-v1.json")
    folder = snapshot or base
    meta, results = [load(folder / name) for name in ("baseline.json", "results.json")]
    if snapshot:
        require(snapshot.name == meta["version"], "Snapshot version mismatch")
    rules = load(folder / "checks.json")
    require(meta["scope"] == digest(base / "scope-v1.json"), "Scope changed. Publish a new version with an explicit migration.")
    require([t["id"] for t in plan] == list("ABCDEFGHIJKLMNOPQRSTUVWX"), "Missing track")
    evidence = {}
    for file, expected in meta["files"].items():
        path = base / "evidence" / meta["version"] / file
        if snapshot and (snapshot / "evidence" / file).is_file():
            path = snapshot / "evidence" / file
        require(digest(path) == expected, f"Changed evidence {file}")
        evidence[file] = path.read_text().splitlines()
    rows = []
    seen = set()
    for t in plan:
        code = t["id"]
        require(set(t["uses"]) <= seen, f"Invalid dependency {code}")
        seen.add(code)
        require(list(t["checks"]) == [code+f"{i:02}" for i in range(1,6)], "Missing criterion")
        for key, text in t["checks"].items():
            result = results.pop(key, {})
            status = result.get("state", "verified" if "evidence" in result else "open")
            require(status in ("open", "verified", "active", "blocked", "regressed"), f"Invalid status {key}")
            links = []
            partial_integral = key == "H05" and meta["version"] == "0.1.31"
            if partial_integral:
                require(status == "active" and "Wolfram kernel comparison pending" in result.get("reason",""),
                        "Integral comparison has no native kernel evidence")
                from array_reference import validate_integrals
                validate_integrals(base, meta, evidence, load, digest)
            if status == "verified" or partial_integral:
                require(result["version"] == meta["version"], f"Stale result {key}")
                required = rules.get(key)
                require(required and required == result["evidence"], f"Unreviewed evidence for {key}")
                for file, anchors in result["evidence"].items():
                    require(file in evidence and anchors, f"No evidence for {key}")
                    positions = []
                    for line in anchors:
                        n = next((i for i, actual in enumerate(evidence[file], 1) if line and line in actual), None)
                        require(n is not None, f"{key} missing {line}")
                        positions.append(n)
                    links.append(f'{REPO}/blob/main/conformance/evidence/{meta["version"]}/{file}#L{min(positions)}')
                if key in ("C03", "I05", "D02", "D03", "D04", "D05", "F02", "F03", "N02", "N03", "N05", "P02", "P03", "P04", "P05", "Q01", "Q03", "Q04", "Q05"):
                    validate_replay(evidence, meta, key)
                if key == "I02":
                    require("proof.json" in required, "Missing Lean receipts")
                    validate_proof(load(base / "evidence" / meta["version"] / "proof.json"), meta["version"])
                if key == "I03":
                    require("runtime-proofs.log" in required, "Missing Rust receipts")
                    validate_runtime(evidence["runtime-proofs.log"], meta["rust"])
                if key in WEB_TESTS:
                    validate_web(evidence, meta, key)
                if key in ("B04","B05","E02","E03","E04","E05","F04","F05","G02","G05","H03","H04"):
                    from array_reference import validate_arrays
                    for feature in ("L03", "L04"):
                        validate_web(evidence, meta, feature)
                    validate_arrays(base, meta, evidence, load, digest)
                    if key == "H03":
                        from array_reference import validate_domains
                        validate_domains(base, meta, evidence, load, digest)
                    if key == "H04":
                        from array_reference import validate_precision
                        validate_precision(base, meta, evidence, load, digest)
                    if key == "G05":
                        from array_reference import validate_neural
                        validate_neural(base, meta, evidence, load, digest)
                    if key == "G02":
                        from array_reference import validate_seasonal
                        validate_seasonal(base, meta, evidence, load, digest)
                    if key == "F05":
                        from array_reference import validate_models
                        validate_models(base, meta, evidence, load, digest)
                    if key == "F04":
                        from array_reference import validate_inference
                        validate_inference(base, meta, evidence, load, digest)
                    if key == "E05":
                        from array_reference import validate_queries
                        validate_queries(base, meta, evidence, load, digest)
                    if key == "E04":
                        from array_reference import validate_datasets
                        validate_datasets(base, meta, evidence, load, digest)
                    if key == "E03":
                        from array_reference import validate_exchange
                        validate_exchange(base, meta, evidence, load, digest)
                    if key == "E02":
                        from array_reference import validate_stations
                        validate_stations(base, meta, evidence, load, digest)
                    if key == "B05":
                        from array_reference import validate_updates
                        validate_updates(base, meta, evidence, load, digest)
                if key == "N04":
                    validate_iq(evidence, meta)
                if key == "R01":
                    validate_diagram(evidence, meta)
                if key == "R03":
                    validate_hybrid(evidence, meta)
                if key in ("G03", "G04"):
                    validate_learning(evidence, meta)
                if key == "R04":
                    validate_project(evidence, meta)
                if key == "R05":
                    validate_controller(evidence, meta)
                if key == "K04":
                    from profile_reference import validate_profiles
                    current = dict(meta, web=meta["profile_web"])
                    for feature in WEB_TESTS:
                        validate_web(evidence, current, feature)
                    validate_profiles(evidence, current)
                if key == "S03":
                    from composition_reference import validate_composition
                    validate_composition(evidence, meta)
                if key == "S04":
                    validate_bridge(evidence, meta)
                if key in ("S01","S02"):
                    validate_packages(evidence, meta)
                if key == "T02":
                    validate_performance(evidence, meta)
                if key == "V04":
                    validate_linux(evidence, meta["version"])
                require(links, f"No evidence for {key}")
                require(key != "X05" or all(r["credit"] for r in rows), "Final acceptance requires all preceding checks")
            elif status in ("blocked", "regressed"):
                require(result.get("reason"), f"Missing reason {key}")
            rows.append(dict(id=key, phase=t["phase"], track=t["area"], reference=t["reference"],
                             state=status, credit=int(status=="verified"),
                             completion="100%" if status=="verified" else "0%", criterion=text,
                             evidence=" ".join(links), note=result.get("reason","")))
    require(not results, "Unknown criteria in results")
    return plan, meta, rows


def tally(group):
    n = sum(r["credit"] for r in group)
    return n, len(group), f"{n/len(group):.1%}".replace(".0%", "%")


def history(base, current, partial=()):
    records = []
    for path in (base / "history").glob("*/baseline.json"):
        _, meta, rows = score(base, path.parent)
        records.append((meta["version"], rows))
    records.append(current)
    require(len(records) == len(set(v for v,_ in records)), "Duplicate release")
    records.sort(key=lambda row: tuple(int(x) for x in row[0].split(".")))
    require(records[-1][0] == current[0], "Obsolete current baseline")
    revisions = {}
    for path in sorted((base / "revisions").glob("*/*/baseline.json")):
        _, meta, rows = score(base, path.parent)
        revisions.setdefault(meta["version"], []).append((meta.get("profile_web", meta["web"]), rows))
    require(set(revisions) <= {v for v, _ in records}, "Unknown web baseline")
    output = ["## Release history", "", "| Release | Verified | Progress | Newly verified | Reopened |",
              "|---|---:|---:|---|---|"]
    prior = None
    timeline = []
    for version, rows in records:
        for revision, previous in revisions.get(version, []):
            timeline.append((version, previous, " · web " + revision[:8]))
        timeline.append((version, rows, ""))
    previous_version = timeline[-1][0]
    for version, rows, tested in partial:
        if version.startswith(("batch-", "certify-", "migrate-")):
            timeline.append((version, rows, " · Rust companion"))
            continue
        if version == "session-rc15":
            timeline.append((version, rows, " · RF and feedback references"))
            continue
        if version == "delivery-rc5":
            timeline.append((version, rows, " · Offline installers"))
            continue
        if version == "recovery-rc2":
            timeline.append((version, rows, " · Build review and recovery"))
            continue
        if version == "window-v1":
            timeline.append((version, rows, " · Radio runtime"))
            continue
        if version.startswith("inventory-"):
            timeline.append((version, rows, " · Compatibility inventory"))
            continue
        if version.startswith("accelerators-"):
            timeline.append((version, rows, " · Hardware replay"))
            continue
        if version.startswith("performance-"):
            timeline.append((version, rows, " · Native performance"))
            continue
        if version.startswith("notebook-history-"):
            timeline.append((version, rows, " · Notebook and offline replay"))
            continue
        if version.startswith("studio-"):
            timeline.append((version, rows, " · Studio only"))
            continue
        require(tuple(map(int, version.split("."))) > tuple(map(int, previous_version.split("."))),
                "Partial releases must follow the full baseline in order")
        previous_version = version
        timeline.append((version, rows, f" · {tested} verified on this release"))
    for version, rows, suffix in timeline:
        a,b,percent = tally(rows)
        ids = {r["id"] for r in rows if r["credit"]}
        def links(keys):
            return ", ".join(f"[{k}](#track-{k[0].lower()})" for k in sorted(keys)) or "—"
        if prior is not None:
            for key, tag in (("S01","pkg-v0.1.0"),("S04","sdk-v0.1.0"),("S03","pkg-v0.2.0")):
                if key in ids - prior:
                    suffix = f" · [{tag}]({REPO}/releases/tag/{tag})"
        gains = "Baseline" if prior is None else links(ids - prior)
        losses = "—" if prior is None else links(prior - ids)
        link = (f"{REPO}/tree/main/conformance/evidence/{version}" if version.startswith(("studio-", "batch-", "certify-", "migrate-", "performance-", "accelerators-", "inventory-", "window-", "recovery-", "notebook-history-", "session-"))
                else f"{REPO}/releases/tag/v{version}")
        output.append(f"| [{version}]({link}){suffix} | {a}/{b} | {percent} | {gains} | {losses} |")
        prior = ids
    return output


def remaining_work(rows, pending_blocks=()):
    """Keep the work queue tied to the same evidence credits as the dashboard."""
    pending = {r["id"]: r for r in rows if not r["credit"]}
    lines = ["## Remaining work", "",
             f"**{len(pending)} open criteria.** Select a code to inspect the evidence. "
             "A partial test result does not earn a fraction of a point.", ""]
    groups = [
        ("Execution and replay", [
            ("U02", "Measure input, recursion, memory, work and output at the exact limit and one step over it. Cover implicit work, foreign memory, browser workers and recovery after a refusal."),
            ("U03", "Replay a project with and without each file or tool grant. Verify redaction, offline operation and project separation in direct, isolated, embedded, browser and assistant paths."),
            ("W05", "Resolve licensed Wolfram and calibrated RF traces." + (" Rerun CUDA on the SM 110 host." if "cuda" in pending_blocks else "") + " Reconcile future edits with the frozen inventory and run complete workflows on clean systems with pinned inputs, versions and output."),
            ("X03", "Reproduce the entire candidate on an independent host. Repeat cold and warm timings under contention with identical-binary controls. Include selection time, accessibility, reference parity and prior regressions."),
        ]),
        ("Reference studies and measurements", [
            ("H05", "Run the conditional integration study with a licensed Wolfram kernel. Compare conditions, substitutions, identities and exported reasoning."),
            ("O04", "Replay instrument import, matching, bandwidth, uncertainty and exports with MATLAB RF Toolbox on the same inputs."),
            ("O05", "Compare approved calibrated VNA and spectrum readings against the model at matching reference planes. Publish uncertainty and residuals."),
            ("R02", "Compare sample and event times against the independent Simulink model, including the multirate loop."),
            ("X02", "Run the common workload against every declared reference product with pinned versions, inputs, tolerances and raw outputs."),
        ]),
        ("Installation and participant studies", [
            ("V02", "Verify signatures and notarization on Apple silicon and Intel hardware. Record clean installation, update and removal."),
            ("V03", "Verify a signed Windows installer on clean hardware through installation, update, repair, replay and removal."),
            ("W02", "Observe a first-time scientist completing the report. Retain the result, task timing and failure notes separately from the automated controls."),
            ("W03", "Observe an independent engineer rebuilding the marker design and explaining the comparison. Retain timings and the saved design."),
        ]),
        ("Final review", [
            ("X05", "After all other criteria pass, publish the scope, remaining differences, independent report and verified release archive."),
        ]),
    ]
    planned = {key for _, tasks in groups for key, _ in tasks}
    groups.append(("Other open criteria", [(key, r["criterion"]) for key, r in pending.items()
                                            if key not in planned]))
    for title, tasks in groups:
        active = [(key, text) for key, text in tasks if key in pending]
        if active:
            lines += ["### " + title, ""]
            lines += [f"- [{key}](./dashboard.html#{key}) · {text}" for key, text in active]
            lines.append("")
    return lines


def render(base=BASE):
    plan, meta, baseline = score(base)
    rows = [r.copy() for r in baseline]
    import inventory_evidence as inventory
    import accelerator_evidence as devices
    import performance_evidence as perf
    import migration_evidence as migration
    import history_evidence as notebook_log
    import debugger_evidence as debugger
    study_labels = {}
    partial = []
    coverage = ""
    timing = ""
    queue = load(base / "evidence/worker-rc21/reviewed.json")
    date = meta["tested"]
    if meta["version"] == "0.1.16":
        from matrix_reference import check_study
        study = load(base / "matrix.json")
        study_labels = check_study(base, study, load, digest, validate_web)
        origins = {row["id"]:meta["version"] for row in rows if row["credit"]}
        # Only reviewed releases participate. A missing folder must stop generation.
        releases = (study["version"], "0.1.18", "0.1.19", "0.1.20", "0.1.21", "0.1.22", "0.1.23", "0.1.24", "0.1.25", "0.1.26", "0.1.27", "0.1.28", "0.1.29", "0.1.30", "0.1.31")
        for version in releases:
            folder = base / "partial" / version
            _, replay, checked = score(base, folder)
            require(set(load(folder / "checks.json")) == set(load(folder / "results.json")),
                    "Incomplete partial release")
            date = max(date, replay["tested"])
            if version == study["version"]:
                require(all(study[k] == replay[k] for k in ("web", "rust", "release", "wasm", "kernel", "scope"))
                        and study["files"].items() <= replay["files"].items(), "Mismatched partial release")
                root = f"{REPO}/blob/main/conformance/evidence/{version}"
                matrix = next(r for r in checked if r["id"] == "C05")
                require(matrix["state"] == "open", "Conflicting C05 records")
                matrix.update(credit=1, completion="100%", state="verified",
                              evidence=" ".join(f"{root}/{name}" for name in study_labels))
            else:
                tag = replay["web"][:12]
                study_labels.update({"integrals.log":"Integral platforms", "integral-results.json":"Derivations",
                                     "integrals.html":"Integral explorer", "domains.log":"Domain platforms", "domains-results.json":"Conditional solutions",
                                     "domains.html":"Domain explorer", "precision.log":"Precision platforms", "precision-results.json":"Numeric comparisons",
                                     "precision.html":"Precision explorer", "calibration.html":"Calibration chart", "neural.log":"Neural platforms", "neural-vulkan.json":"Vulkan training",
                                     "neural-metal.json":"Metal training", "seasonal.log":"Forecast platforms", "seasonal-results.json":"Held-out predictions",
                                     "forecast.svg":"Prediction intervals", "models.log":"Model platforms", "models-results.json":"Model estimates",
                                     "report.html":"Model report", "r-actual.txt":"R model controls",
                                     "inference.log":"Inference platforms", "inference-results.json":"Base R comparison",
                                     "queries.log":"Query platforms", "query-results.json":"SQLite and peak memory",
                                     "datasets.log":"Dataset checks", "dataset-results.json":"Array coordinates",
                                     "exchange.log":"File conversion checks", "exchange-results.json":"PyArrow comparisons",
                                     "stations.log":"Station platforms", "station-r.log":"R comparison",
                                     "station-native.json":"Native tables", "station-wasm.json":"WebAssembly tables",
                                     "station-browser.json":"Studio tables", "mutation-native.json":"Native updates", "mutation-wasm.json":"WebAssembly updates",
                                     "mutation-browser.json":"Receiver repairs", "comparisons.txt":"Julia and Octave",
                                     "writes.log":"Assignment checks", "arrays.log":"Platform checks", "arrays-native.json":"Native arrays",
                                     "arrays-wasm.json":"WebAssembly arrays", "arrays-browser.json":"Receiver exports",
                                     f"web-{tag}.txt":"Candidate tests", f"live-{tag}.txt":"Production tests",
                                     f"site-{tag}.log":"Deployed files"})
            for row, current in zip(rows, checked, strict=True):
                key = row["id"]
                require(key == current["id"], "Partial release order changed")
                if current["state"] in ("blocked", "regressed", "active"):
                    row.update(current)
                    origins.pop(key, None)
                elif current["credit"] and row["state"] != "regressed":
                    row.update(current)
                    origins[key] = version
            # Record the distinct cumulative score before later releases replace any evidence.
            partial.append((version, [r.copy() for r in rows], sum(v == version for v in origins.values())))
            if version == "0.1.31":
                import smith_reference
                import publication_reference
                import field_reference
                import site_reference
                # Studio studies have their own web revisions. Keep every snapshot
                # so a later browser capability never backdates a native release.
                studies = [
                    ("M04", smith_reference, "Synthetic sweep with signed bounds and reversible coordinates."),
                    ("M05", publication_reference, "Million-sample line navigation, linked table and three figure formats."),
                    ("M03", field_reference, "Thermal volume, three slice axes, clipped picks and camera replay."),
                    ("Q02", site_reference, "Modeled sites, georeferenced profiles, outages, cost and map exports. Field validation pending."),
                ]
                for key, module, note in studies:
                    record = module.check_studio(base, load, digest)
                    date = max(date, record["tested"])
                    row = next(r for r in rows if r["id"] == key)
                    require(row["state"] == "open", f"Conflicting Studio study for {key}")
                    study_labels.update(module.LABELS)
                    root = f"{REPO}/blob/main/conformance/evidence/{module.ID}"
                    row.update(credit=1, completion="100%", state="verified", note="Studio only. " + note,
                               evidence=" ".join(f"{root}/{name}" for name in module.LABELS))
                    origins[key] = module.ID
                    partial.append((module.ID, [r.copy() for r in rows], 1))
        # Record the narrower native study after the four Studio-only releases.
        # Each older row keeps its own evidence and version.
        import exception_reference as recovery
        record = recovery.check(base, load, digest)
        date = max(date, record["tested"])
        language = next(r for r in rows if r["id"] == "A03")
        require(language["state"] == "open", "Conflicting language study for A03")
        root = f"{REPO}/blob/main/conformance/evidence/{recovery.VERSION}"
        study_labels.update(recovery.LABELS)
        language.update(credit=1, completion="100%", state="verified",
                        note="Numeric snapshot closures, lexical handlers, recursion, call locations and rollback. Five native targets and Studio.",
                        evidence=" ".join(f"{root}/{name}" for name in recovery.LABELS))
        origins["A03"] = recovery.VERSION
        partial.append((recovery.VERSION, [r.copy() for r in rows], 1))

        import format_reference as formatting
        record = formatting.check(base, load, digest)
        date = max(date, record["tested"])
        row = next(r for r in rows if r["id"] == "A05")
        require(row["state"] == "open", "Conflicting formatting study for A05")
        root = f"{REPO}/blob/main/conformance/evidence/{formatting.VERSION}"
        study_labels.update(formatting.LABELS)
        row.update(credit=1, completion="100%", state="verified",
                   note="56 module files, 5,595 token locations and 257 generated inputs. Five native targets and Studio.",
                   evidence=" ".join(f"{root}/{name}" for name in formatting.LABELS))
        delivery = next(r for r in rows if r["id"] == "V05")
        require(delivery["state"] == "open", "Conflicting release evidence for V05")
        delivery.update(state="active",
                        note="Linux package reconstruction and rollback, CLI and browser signatures checked. Full compiler and signed installer reproduction remain open.",
                        evidence=f"{REPO}/tree/v0.1.33/examples/conformance/0.1.33")
        origins["A05"] = formatting.VERSION
        partial.append((formatting.VERSION, [r.copy() for r in rows], 1))
        import editor_reference as editor
        record = editor.check(base, load, digest)
        date = max(date, record["tested"])
        root = f"{REPO}/blob/main/conformance/evidence/{editor.ID}"
        study_labels.update(editor.LABELS)
        for key, note in (
            ("K02", "Nested Unicode paths, signature completion, help, jump, safe function rename and diagnostics."),
            ("U05", "Legacy migration, checksum damage, previous save, manual backup, project rollback and recalculation."),
        ):
            row = next(r for r in rows if r["id"] == key)
            require(row["state"] == "open", f"Conflicting Studio project study for {key}")
            row.update(credit=1, completion="100%", state="verified", note="Studio only. " + note,
                       evidence=" ".join(f"{root}/{name}" for name in editor.LABELS))
            origins[key] = editor.ID
        partial.append((editor.ID, [r.copy() for r in rows], 2))
        import assistant_reference as assistant
        record = assistant.check(base, load, digest)
        date = max(date, record["tested"])
        root = f"{REPO}/blob/main/conformance/evidence/{assistant.ID}"
        study_labels.update(assistant.LABELS)
        for key, note in (
            ("J02", "Five local question-to-script studies, editable cells, units, assumptions and fresh CLI replay."),
            ("J03", "Per-result data and cell provenance, run IDs, hypothesis limits, unsupported citation and changed-result rejection."),
            ("J04", "Dedicated worker for generated studies, closed expressions, I/O denial, resource ceilings, stop, timeout and retry."),
            ("J05", "Held-out evaluation v1. Solved 28 of 48 valid tasks (58.3%), declined 20 and rejected 8 invalid controls. Credit is for scoring and failure analysis."),
        ):
            row = next(r for r in rows if r["id"] == key)
            require(row["state"] == "open", f"Conflicting assistant study for {key}")
            row.update(credit=1, completion="100%", state="verified", note="Studio only. " + note,
                       evidence=" ".join(f"{root}/{name}" for name in assistant.LABELS))
            origins[key] = assistant.ID
        partial.append((assistant.ID, [r.copy() for r in rows], 4))
        import access_reference as access
        record = access.check(base, load, digest)
        date = max(date, record["tested"])
        root = f"{REPO}/blob/main/conformance/evidence/{access.ID}"
        study_labels.update(access.LABELS)
        row = next(r for r in rows if r["id"] == "K05")
        require(row["state"] == "open", "Conflicting Studio accessibility study")
        row.update(credit=1, completion="100%", state="verified",
                   note="Studio only. Chromium keyboard workflow, accessibility tree, contrast, zoom, three sizes, offline execution and renderer crash recovery. Spoken feedback remains untested.",
                   evidence=" ".join(f"{root}/{name}" for name in access.LABELS))
        origins["K05"] = access.ID
        partial.append((access.ID, [r.copy() for r in rows], 1))
        import batch_reference as batch
        record = batch.check(base, load, digest)
        date = max(date, record["tested"])
        root = f"{REPO}/blob/main/conformance/evidence/{batch.ID}"
        study_labels.update(batch.LABELS)
        row = next(r for r in rows if r["id"] == "T04")
        require(row["state"] == "open", "Conflicting batch result")
        row.update(credit=1, completion="100%", state="verified",
                   note="Rust companion for JMax 0.1.33. Matched 128 seeded scalar results and their reduction on two Linux x86-64 hosts, with cancellation, checkpoint repair and transfer.",
                   evidence=" ".join(f"{root}/{name}" for name in batch.LABELS))
        origins["T04"] = batch.ID
        partial.append((batch.ID, [r.copy() for r in rows], 1))
        import notebook_proofs as proofs
        record = proofs.check(base, load, digest)
        date = max(date, record["tested"])
        root = f"{REPO}/blob/main/conformance/evidence/{proofs.ID}"
        study_labels.update(proofs.LABELS)
        row = next(r for r in rows if r["id"] == "I04")
        require(row["state"] == "open", "Conflicting notebook proof")
        row.update(credit=1, completion="100%", state="verified",
                   note="JMax 0.1.33 with Rust companion and Lean 4.36.0. 22 rational bounds, target and dimension checks across 13 scalar cells. Linux and Apple silicon, 64 corners and selective invalidation. Browser compares sources only.",
                   evidence=" ".join(f"{root}/{name}" for name in proofs.LABELS))
        origins["I04"] = proofs.ID
        partial.append((proofs.ID, [r.copy() for r in rows], 1))
        record = debugger.check(base, load, digest)
        date = max(date, record["tested"])
        root = f"{REPO}/blob/main/conformance/evidence/{debugger.ID}"
        row = next(r for r in rows if r["id"] == "K03")
        require(row["state"] == "open", "Conflicting Studio debugger")
        row.update(credit=1, completion="100%", state="verified",
                   note="Studio recorded single-file debugger. Conditional stop at the second call, three frames, 39 J watch, runtime failure and source recovery at two screen sizes. No live process control.",
                   evidence=" ".join(f"{root}/{name}" for name in debugger.LABELS))
        origins["K03"] = debugger.ID
        partial.append((debugger.ID, [r.copy() for r in rows], 1))
        record = notebook_log.check(base, load, digest)
        date = max(date, record["tested"])
        root = f"{REPO}/blob/main/conformance/evidence/{notebook_log.ID}"
        row = next(r for r in rows if r["id"] == "L05")
        require(row["state"] == "open", "Conflicting notebook history")
        row.update(credit=1, completion="100%", state="verified",
                   note="Notebook file collaboration. Three roles, six signed revisions, conflict resolution, revocation and offline recovery. Linux and Apple silicon replay the pinned WebAssembly engine.",
                   evidence=" ".join(f"{root}/{name}" for name in notebook_log.LABELS))
        origins["L05"] = notebook_log.ID
        partial.append((notebook_log.ID, [r.copy() for r in rows], 1))
        record = migration.check(base, load, digest)
        date = max(date, record["tested"])
        root = f"{REPO}/blob/main/conformance/evidence/{migration.ID}"
        row = next(r for r in rows if r["id"] == "S05")
        require(row["state"] == "open", "Conflicting migration evidence")
        row.update(credit=1, completion="100%", state="verified",
                   note="Rust importer with JMax 0.1.33 on Linux and Apple silicon. Eleven conversions and five rejections. MATLAB inputs checked in Octave and Wolfram expressions against arithmetic controls. Native MATLAB and Mathematica parity remains open.",
                   evidence=" ".join(f"{root}/{name}" for name in migration.LABELS))
        origins["S05"] = migration.ID
        partial.append((migration.ID, [r.copy() for r in rows], 1))
        record = perf.check(base, load, digest)
        date = max(date, record["tested"])
        root = f"{REPO}/blob/main/conformance/evidence/{perf.ID}"
        row = next(r for r in rows if r["id"] == "T05")
        require(row["state"] == "open", "Conflicting performance study")
        row.update(credit=1, completion="100%", state="verified",
                   note="JMax 0.1.33 and 0.1.32, Julia, R and GNU Octave on one Linux CPU. All four workload budgets passed. JMax started faster and took longer on warm edits than all three references. Rejection tests cover a slowdown, missing data and a wrong answer.",
                   evidence=" ".join(f"{root}/{name}" for name in perf.LABELS))
        origins["T05"] = perf.ID
        partial.append((perf.ID, [r.copy() for r in rows], 1))
        record = devices.check(base, load, digest)
        date = max(date, record["tested"])
        root = f"{REPO}/blob/main/conformance/evidence/{devices.ID}"
        row = next(r for r in rows if r["id"] == "T03")
        require(row["state"] == "open", "Conflicting accelerator study")
        row.update(credit=1, completion="100%", state="verified",
                   note="Packet delivery model on CPU, Metal, browser WebGPU and CUDA. Both seeds passed all 300 values and 21 gradient checks per run. Includes CPU fallback, strict device requests, the 65,536-row case and five rejected limits. Native builds are experimental.",
                   evidence=" ".join(f"{root}/{name}" for name in devices.LABELS))
        origins["T03"] = devices.ID
        partial.append((devices.ID, [r.copy() for r in rows], 1))
        record = inventory.check(base, load, digest)
        date = max(date, record["tested"])
        root = f"{REPO}/blob/main/conformance/evidence/{inventory.ID}"
        row = next(r for r in rows if r["id"] == "X01")
        require(row["state"] == "open", "Conflicting compatibility inventory")
        row.update(credit=1, completion="100%", state="verified",
                   note="Versioned scope covering 11 ecosystem profiles, 120 workflows, 99 commands, 92 MCP schemas, 17 WebAssembly declarations, syntax and 576 function names. The inventory distinguishes declared names, rejected calls and numerical evidence. X02 through X05 remain separate.",
                   evidence=" ".join(f"{root}/{name}" for name in inventory.LABELS))
        origins["X01"] = inventory.ID
        partial.append((inventory.ID, [r.copy() for r in rows], 1))
        inventory.check_limits(base, load, digest)
        row = next(r for r in rows if r["id"] == "U02")
        require(row["state"] == "open" and not row["credit"], "Conflicting resource study")
        study = f"{REPO}/blob/main/examples/conformance/limits-v1"
        row.update(state="active",
                   note="Eight evaluation limits exercised across the CLI, MCP and WebAssembly on Linux and Apple silicon. Session reuse also survives excessive source and token counts. Full recursion, intermediate memory and per-command input and output coverage remain open.",
                   evidence=f"{study}/README.md {study}/limits.py {study}/linux-x86_64-limits.json {study}/macos-arm64-limits.json")
        inventory.check_isolation(base, load, digest)
        row = next(r for r in rows if r["id"] == "U03")
        require(row["state"] == "open" and not row["credit"], "Conflicting permission study")
        study = f"{REPO}/blob/main/examples/conformance/isolation-v1"
        row.update(state="active",
                   note="Native MCP grants, private staging, credential filters and Studio include consent exercised. Full confinement, persistence review and all tool paths remain open.",
                   evidence=f"{study}/README.md {study}/grants.py {study}/privacy.mjs")
        inventory.check_engineer(base, load, digest)
        row = next(r for r in rows if r["id"] == "W03")
        require(row["state"] == "open" and not row["credit"], "Conflicting engineer replay")
        study = f"{REPO}/blob/main/examples/conformance/engineer-v1"
        row.update(state="active",
                   note="Prepared the signal, energy and delivery task. Eleven outputs from the reference notebook match independent calculations on two platforms. An engineer still needs to rebuild the design, compare it and explain the result.",
                   evidence=f"{study}/TASK.md {study}/README.md {study}/review.py")
        inventory.check_manual(base, load, digest)
        row = next(r for r in rows if r["id"] == "W05")
        require(row["state"] == "open" and not row["credit"], "Conflicting manual replay")
        study = f"{REPO}/blob/main/examples/conformance/manual-v1"
        row.update(state="active",
                   note="Nine chapters and two example guides exercised on Linux x86-64 and Apple silicon. Preview passed 141 of 141 commands per host. Release 0.1.33 passed 136 with five missing viewers. Full clean-machine and migration coverage remains open.",
                   evidence=f"{study}/README.md {study}/replay.py {study}/viewer.json")
        inventory.check_references(base, load, digest)
        row = next(r for r in rows if r["id"] == "X02")
        require(row["state"] == "open" and not row["credit"], "Conflicting common workload evidence")
        study = f"{REPO}/blob/main/examples/conformance/science-v1"
        row.update(state="active",
                   note="Linux x86-64, Apple silicon and WebAssembly match 115 fixed numerical examples and a receiver energy study against GNU Octave, R and Julia. The study identifies formula equivalents. Full workload replay including MATLAB, Simulink and Mathematica remains open.",
                   evidence=f"{study}/README.md {study}/comparison.csv {study}/receiver.jmnb {study}/reference.txt")
        release = f"{REPO}/blob/main/conformance/evidence/notebook-rc2/README.md"
        sessions = f"{REPO}/tree/main/examples/conformance/sessions-v1"
        for key, note in {
            "X03":"Native builds on Linux and Apple silicon passed 248 Rust tests and 141 manual commands each. Complete independent release replay remains open.",
            "W02":"An anonymized observer sheet, raw readings, reporting task and independent numerical checker are ready. First-time scientist participation is pending."
        }.items():
            row = next(r for r in rows if r["id"] == key)
            require(row["state"] == "open" and not row["credit"], "Conflicting preview evidence")
            row.update(state="active", note=note, evidence=sessions+"/README.md" if key=="W02" else release)
        row = next(r for r in rows if r["id"] == "X02")
        row["note"] += " Notebook rc.2 also passed the 124-case suite against stored R, Julia and Octave controls."
        row["evidence"] += " " + release
        import window_evidence as window
        record = window.check(base, load, digest)
        date = max(date, record["tested"])
        row = next(r for r in rows if r["id"] == "W04")
        require(row["state"] == "open" and not row["credit"], "Conflicting research study")
        row.update(credit=1, completion="100%", state="verified",
                   note="Published a symbolic radio runtime study with independent Lean verification on Apple silicon and Linux, exact controls at 32 corners and a rejected longer transmission. The design inputs are synthetic.",
                   evidence=f"{REPO}/blob/main/examples/conformance/{window.ID}/README.md {REPO}/blob/main/conformance/evidence/{window.ID}/linux.json {REPO}/blob/main/conformance/evidence/{window.ID}/mac.json")
        origins["W04"] = window.ID
        partial.append((window.ID, [r.copy() for r in rows], 1))
        import recovery_evidence as recovery
        recovery.check(base,load,digest)
        evidence = f"{REPO}/blob/main/conformance/evidence/{recovery.ID}"
        for key, note, report in [
            ("U04","Reviewed all 423 locked packages, verified signed provenance and rebuilt on Linux and Apple silicon. Seven original advisory matches cleared. The rc.2 license findings were resolved for all 41 first-party packages in rc.3. Both maintenance warnings cleared in rc.4.","review.json"),
            ("X04","Replayed five historical correctness incidents on released and clean native builds and the production browser kernel. A fresh production Studio installation restored offline after removal and corruption of cached assets, preserved edits and returned to the repaired primary.","studio.json")
        ]:
            row=next(r for r in rows if r["id"]==key)
            require(row["state"]=="open" and not row["credit"],"Conflicting recovery evidence")
            row.update(credit=1,completion="100%",state="verified",note=note,
                       evidence=f"{evidence}/README.md {evidence}/{report} {evidence}/manifest.json")
            origins[key]=recovery.ID
        import preview_evidence as preview
        preview.check(base,load,digest)
        for row in rows:
            note = {
                "U02":"The rc.5 native matrix, vector and sparse readers bound input and reject malformed and nonfinite values. Limits on downstream solver cost are incomplete.",
                "U03":"Unix MCP now rejects multiply linked input snapshots. Native grant and transport tests passed on both systems.",
                "U04":"The rc.5 review covered 425 components with no advisory or license findings. Cargo manifest warnings were resolved for both CLI workspaces.",
                "V05":"Both rc.5 CPU executables and archives reproduced byte for byte using separate builds per platform. Update, rollback and damage checks passed.",
                "W05":"Each rc.5 CPU preview passed 187 guide commands including 46 CLI reference commands. Linux repeated them in an isolated container. A separate Apple Metal build ran the GPU example.",
                "X02":"Both rc.5 native targets and the rc.4 browser kernel matched 124 fresh Julia, Octave and R comparisons.",
                "X03":"Both native targets passed 503 Rust tests across the selected crates. A separate Apple Metal build passed 1,884 CPU and GPU comparisons on two seeds."
            }.get(row["id"])
            if note:
                row["note"] += " " + note
                if row["id"]!="U04":
                    row["evidence"] += f" {REPO}/blob/main/conformance/evidence/{preview.ID}/README.md"
        import qualification_evidence as kit
        kit.check(base, load, digest)
        notes = {
            "H05": "The offline rc.5 kit repeated the 38 derivations on Linux and Apple silicon.",
            "O04": "The kit imports one-port files and checks bandwidth across three resistance settings. RF Toolbox comparison remains open.",
            "O05": "The trace checker rejects inconsistent calibration and reference metadata. Only synthetic controls have run.",
            "R02": "GNU Octave 11.3.0 agreed at all 241 grid points within 4.22e-15.",
            "U02": "The kit tested MCP request limits and recovery on both CPU platforms.",
            "U03": "The Linux kit also ran offline with a read-only filesystem and an unprivileged account.",
            "V05": "Linux and macOS each rebuilt both study archives with identical checksums.",
            "W02": "The offline scientist control passed on both platforms. No participant data.",
            "W03": "The offline engineering control passed on both platforms. No participant data.",
            "W05": "The extracted kit passed 14 suites, 11 translations and five expected rejections on each CPU platform.",
            "X02": "The two-clock controller now includes a 241-point independent Octave comparison.",
            "X03": "A second Apple silicon host reproduced both kit executables and passed 506 Rust tests including doctests."
        }
        for row in rows:
            if row["id"] in notes:
                row["note"] = (row["note"] + " " + notes[row["id"]]).strip()
                row["evidence"] = (row["evidence"] +
                    f" {REPO}/blob/main/conformance/evidence/{kit.ID}/README.md").strip()
        import project_replay
        project_replay.check(base, load, digest)
        progress = {
            "U02": "The optional Linux runner passed input, compute, nesting, batch and aggregate output limits.",
            "U03": "All 92 single-tool grants rejected the 8,372 out-of-scope calls on each CPU target. Other data paths still need review.",
            "V05": "Both systems reproduced the project bundle. All 99 command usages and 92 MCP input schemas were retained. Four permission options were added.",
            "W05": "Package, dispatch and SDK instructions passed on both systems and in a clean Linux container. Seven indexed CLI examples and 12 boundary commands passed on both releases.",
            "X02": "Stable and preview matched six Julia dispatch cases, 69 mpmath controls and the NumPy and SciPy notebook references.",
            "X03": "Both releases passed coordinate checks for nine plotted samples on each CPU target."
        }
        for row in rows:
            if row["id"] in progress:
                row["note"] += " " + progress[row["id"]]
                row["evidence"] += f" {REPO}/blob/main/conformance/evidence/{project_replay.ID}/README.md"
        import browser_replay
        browser_replay.check(base, digest)
        progress = {
            "U02": "Web workers now cap linear memory at 256 MiB per instance and reject reports above 48 Mi characters before JSON parsing. Playground cancellation and recovery passed.",
            "U03": "Temporary Studio and Notebook avoided persistent project storage and passed tab separation and reload tests at both Chromium widths. These modes share the site origin.",
            "W05": "One offline Linux replay ran the manual, CLI, study controls, migration, project and SDK examples. Complete tutorial coverage remains open.",
            "X03": "The clean Linux replay verified six release inputs and exercised stable, preview and rollback under resource limits."
        }
        for row in rows:
            if row["id"] in progress:
                row["note"] += " " + progress[row["id"]]
                row["evidence"] += f" {REPO}/blob/main/conformance/evidence/{browser_replay.ID}/README.md"
        partial.append((recovery.ID,[r.copy() for r in rows],2))
        import delivery_replay
        date = max(date, delivery_replay.check(base, load, digest))
        delivery_url = f"{REPO}/blob/main/conformance/evidence/{delivery_replay.ID}/README.md"
        delivery.update(credit=1, completion="100%", state="verified",
                        note="Both CPU preview installers reproduced byte for byte on Linux and Apple silicon. Published signed checksums, rollback to 0.1.33, changelog, API comparison and platform matrix. OS signing and notarization remain separate.",
                        evidence=delivery_url)
        origins["V05"] = delivery_replay.ID
        for row in rows:
            if row["id"] in ("W05","X03","X02"):
                row["evidence"] += " " + delivery_url
                row["note"] += " " + {
                    "W05":"Catalogued 433 fenced examples and checked seven Studio examples against numerical and figure expectations.",
                    "X03":"A second Linux host replayed the CPU workflows, the web build, Chromium suite and native timing baseline.",
                    "X02":"A second Linux host passed 69 high-precision boundary comparisons and 45 expected rejections."
                }[row["id"]]
        partial.append((delivery_replay.ID,[r.copy() for r in rows],1))
        import field_replay
        date = max(date, field_replay.check(base, load, digest))
        import guard_replay
        date = max(date, guard_replay.check(base, load, digest))
        import tile_replay
        date = max(date, tile_replay.check(base, load, digest))
        import sweep_replay
        date = max(date, sweep_replay.check(base, load, digest))
        import solver_replay
        date = max(date, solver_replay.check(base, load, digest))
        import cpu_replay
        date = max(date, cpu_replay.check(base, load, digest))
        import typed_replay
        date = max(date, typed_replay.check(base, load, digest))
        import job_replay
        date = max(date, job_replay.check(base, load, digest))
        import meter_replay
        date = max(date, meter_replay.check(base, load, digest))
        import stream_replay
        date = max(date, stream_replay.check(base, load, digest))
        import native_replay
        date = max(date, native_replay.check(base, load, digest))
        import release_replay
        date = max(date, release_replay.check(base, load, digest))
        updates = {
            "U02": "Preview 15 bounds combined batch output across both pipes. Isolated Linux processes have an address ceiling by default unless a Lean toolchain is granted. All three hosts passed the launcher boundaries and recovery checks. Implicit solver work, external allocations and browser coverage remain open.",
            "U03": "The isolated runner restricts descriptors and core dumps on both platforms. Three hosts exercised all 99 commands and the REPL, with 200 input and privacy refusals and ten address-limit cases per host. Direct and embedded permissions and the full browser matrix remain open.",
            "W05": "At rc.15, 434 of 438 archived blocks had evidence. Clean Homebrew installation, the ecosystem diagram, numerical study and multirate replay passed.",
            "X03": "Under rotating contention the shared launcher started faster than the pinned selector in all eight comparisons. Seven of 72 p95 comparisons missed the 1.30 ratio. Repeat sustained tests and independent release checks."
        }
        for row in rows:
            if row["id"] in updates:
                row["note"] += " " + updates[row["id"]]
                row["evidence"] += f" {REPO}/blob/main/conformance/evidence/{release_replay.ID}/README.md {REPO}/blob/main/conformance/evidence/{native_replay.ID}/README.md {REPO}/blob/main/conformance/evidence/{stream_replay.ID}/README.md {REPO}/blob/main/conformance/evidence/{meter_replay.ID}/README.md {REPO}/blob/main/conformance/evidence/{job_replay.ID}/README.md {REPO}/blob/main/conformance/evidence/{typed_replay.ID}/README.md {REPO}/blob/main/conformance/evidence/{cpu_replay.ID}/README.md {REPO}/blob/main/conformance/evidence/{solver_replay.ID}/README.md {REPO}/blob/main/conformance/evidence/{sweep_replay.ID}/README.md {REPO}/blob/main/conformance/evidence/{tile_replay.ID}/README.md {REPO}/blob/main/conformance/evidence/{guard_replay.ID}/README.md {REPO}/blob/main/conformance/evidence/{field_replay.ID}/README.md"
        import session_replay
        date = max(date, session_replay.check(base,load,digest))
        record_url = f"{REPO}/blob/main/conformance/evidence/{session_replay.ID}/README.md"
        for key, detail in {
            "O04": "MATLAB RF Toolbox 26.2 and JMax agree on a synthetic Touchstone import, nominal match and two tolerance corners. The largest crossing error is below 0.001 Hz. Calibration is tracked by O05.",
            "R02": "Simulink 26.2 matches the analytic two-rate feedback model on 241 time points, including all 49 samples and 22 events. Maximum difference 4.22e-15.",
        }.items():
            row = next(r for r in rows if r["id"] == key)
            require(not row["credit"], "Duplicate reference study")
            row.update(credit=1, completion="100%", state="verified",note=detail,evidence=record_url)
            origins[key]=session_replay.ID
        for row in rows:
            if row["id"] in ("X02","X03","W05","U02","U03"):
                row["evidence"] += " "+record_url
            if row["id"]=="X02":
                row["note"] += " Both kernels matched 124 cases against MATLAB R2026b, Julia, Octave and R. Broader reference coverage remains open."
        import range_replay
        date = max(date, range_replay.check(base,load,digest))
        for row in rows:
            if row["id"] in ("X03","W05","U02","U03"):
                row["evidence"] += f" {REPO}/blob/main/conformance/evidence/latency-rc16/README.md"
                row["note"] += " " + {
                    "X03":"Linux rc.16 passed 68 of 72 windows. The rc.15 control passed 67 and the shorter scheduling slice passed 67. All four remaining default misses were on the second host.",
                    "W05":"At rc.16 a collection tool covered four pending workflows. Synthetic checks and archived results earn no new replay credit.",
                    "U02":"Linux rc.16 preserved all four measured work thresholds and the numeric bits for 144 cases across three paths.",
                    "U03":"The Linux lab installer uses a separate slot. Both hosts passed the file access, refusal and recovery checks.",
                }[row["id"]]
        import pressure_replay
        date = max(date,pressure_replay.check(base,load,digest))
        changes = {
            "X03": "Independent Linux rebuild matched the rc.16 release hash and passed 1,039 library tests. Ordinary scheduling passed 72/72 in the short replay, then 212/216 across three consecutive cycles. Four different misses remain.",
            "U02": "Each Linux host passed 124 notebooks with exact input and output budgets, refusal at one byte less and successful replay.",
            "U03": "The isolated rc.16 launcher withheld every ungranted notebook on both hosts. All 124 files stayed byte-identical through replay.",
            "X02": "Both Linux hosts matched all 124 isolated rc.16 notebook outputs against retained MATLAB, Julia, R and Octave references. This covers only the fixed numerical study.",
            "W05": "Offline receipt checks now recompute RF residuals, validate the native reports and check versioned artifacts. Four original observations were pending at rc.16.",
        }
        for row in rows:
            if row["id"] in changes:
                row["evidence"] += f" {REPO}/blob/main/conformance/evidence/pressure-rc16/README.md"
                row["note"] += " " + changes[row["id"]]
        import session17_replay
        date = max(date,session17_replay.check(base,load,digest))
        changes = {
            "X03": "With CPU placement the Linux session preview passed 216/216 original, 216/216 alternate and 214/216 all-new latency comparisons under moving load. Linux scheduling passed 215, 216 and 215 respectively. The trials ran separately.",
            "U02": "All 124 Linux notebook cases passed with five simultaneous budgets. Both hosts matched exact work, depth and live Rust heap thresholds. Each individual one-unit deficit was refused twice.",
            "U03": "Both signed rc.17 launchers passed the 100-entry checks. All 124 notebooks were denied without a grant and replayed successfully after the file was granted.",
            "X02": "Two rc.17 Linux hosts matched 124 notebook controls against four retained references. Three paths preserved 144 numeric answers and 83 session frames relative to rc.16.",
            "W05": "At rc.17 the four outstanding blocks matched by content. The receipt checker requires a separate source and provenance review.",
        }
        for row in rows:
            if row["id"] in changes:
                row["evidence"] += f" {REPO}/blob/main/conformance/evidence/session-rc17/README.md"
                row["note"] += " " + changes[row["id"]]
        import square_replay
        date = max(date,square_replay.check(base,load,digest))
        changes = {
            "X03": "With Linux scheduling, rc.18 passed 216/216 original, 216/216 alternate and 216/216 all-new latency comparisons. Startup placement passed 213, 216 and 216 respectively.",
            "U02": "Two Linux hosts reproduced 124 five-budget notebook thresholds and five assistant work, depth and heap boundaries. Browser and foreign allocation coverage remains open.",
            "U03": "The assistant notebook tool passed 124 explicit read and tool grants, independent refusals and streaming recovery on each Linux host.",
            "X02": "All 72 square groups matched independently summed products. The assistant notebook matched all 124 responses. Its smaller calculator accepted 99 of 124 inputs.",
            "W05": "The four pending hashes matched the documents at rc.18. Control reruns cannot establish fresh hardware or licensed observations.",
        }
        for row in rows:
            if row["id"] in changes:
                row["evidence"] += f" {REPO}/blob/main/conformance/evidence/square-rc18/README.md"
                row["note"] += " " + changes[row["id"]]
        import startup_replay
        date = max(date,startup_replay.check(base,load,digest))
        changes = {
            "X03": "Startup-only placement passed the three previously missed windows. The full studies scored 209/216 original, 211/216 alternate and 196/216 all-new. Other misses remain under heavy load.",
            "U02": "Both Linux hosts matched the assistant notebook limits on 124 projects. Batch and streaming checks on one host covered 1,240 one-unit deficits with recovery. Browser workers passed exact input boundaries.",
            "U03": "Offline Studio and Notebook workers refused sensitive input, recovered and cleared project bindings at two viewport widths.",
            "X02": "The two public browser workers matched 124 native cases each at 390 and 1280 pixels. These are cross-path checks within JMax.",
            "W05": "The rc.18 replay passed 141 commands in fresh directories with Lean 4.36.0. Four external workflows needed new observations at that point.",
        }
        for row in rows:
            if row["id"] in changes:
                row["evidence"] += f" {REPO}/blob/main/conformance/evidence/startup-rc18/README.md"
                row["note"] += " " + changes[row["id"]]
        import fair_replay
        date = max(date,fair_replay.check(base,load,digest))
        changes = {
            "U02": "The rc.19 EOF fix passed 24 work-limit cases and 1,240 one-unit reductions across 124 native JSON cases. The scheduler launcher passed 100 entries and 200 refusals. Offline Notebook and Studio workers recovered from four full-slot refusals and 40 input refusals.",
            "U03": "Two simultaneous assistant projects used the same filename with different contents. Each held its original snapshot until explicitly reopened. All 24 unapproved reads were denied and recovered.",
            "X02": "Julia 1.13.5, Octave 11.3.0 and R 4.6.2 each supplied 29,700 unique inputs across four interactive tasks. Each JMax reply was compared against all three.",
            "H05": "The Linux preview reproduced 38 symbolic controls and rejected 12 unsupported expressions and nine changed records. Wolfram comparison is still pending.",
            "O05": "The three simulated trims were checked against archived RF Toolbox data. Calibrated VNA and spectrum observations remain outstanding.",
            "W02": "A private reviewer checks the seven numerical outputs without granting participation credit.",
            "W03": "A private reviewer checks eleven numerical outputs and flags a wrong-sign result. Independent replay and explanation are still pending.",
        }
        for row in rows:
            if row["id"] in changes:
                row["evidence"] += f" {REPO}/blob/main/conformance/evidence/fair-rc18/README.md"
                row["note"] += " " + changes[row["id"]]
        import paired_replay
        date=max(date,paired_replay.check(base,load,digest))
        current=base/"evidence"/paired_replay.ID
        results=load(current/"totals.json")
        levels=results["panels"]
        def scores(key):
            return ", ".join(str(levels[key][k]["passed"]) for k in ("original","confirm","fresh"))
        def summary(key):
            rows=levels[key].values()
            return (f"{sum(r['passed'] for r in rows)}/648 ({scores(key)} out of 216). "
                    f"{sum(r['same_misses'] for r in rows)} repeated and "
                    f"{sum(r['other_misses'] for r in rows)} new misses.")
        timing = (f"Linux rc.21 client and worker on one CPU. Two moving peers scored {summary('tier0')} "
                  f"With eight more fixed peers the score was {summary('tier2')} "
                  "Both comparisons use the same window identities from the rc.20 placement study.")
        changes = {
            "X03": timing,
            "W05": (f"Covered {queue['covered']} of 438 archived blocks. "
                    + ("Fresh Metal and CUDA results were checked alongside the CPU replay. " if "cuda" in queue["reports"]
                       else "The fresh Metal report matched exactly. CUDA is pending. ")
                    + "The Windows ZIP ran on Windows x64. Licensed Wolfram and calibrated RF evidence are pending."),
            "U02": "Linux rc.20 and rc.21 agreed on eight matrix work boundaries, 24 stream checks and 1,240 one-unit refusals covering 124 JSON cases. Full implicit work and allocation limits remain open.",
            "U03": "Each of the rc.20 and rc.21 installers passed 100 entries and 200 refusals. Two same-name projects passed 24 denied reads and 24 permitted replays. These Linux checks cover only the isolated runner.",
            "X02": "The rc.20 and rc.21 reports agree on 124 answers under exact budgets. All 496 comparisons against the saved MATLAB, Julia, R and Octave exports passed. Other workloads remain open.",
            "H05": "Each of the rc.20 and rc.21 studies replayed 38 integrals and rejected 12 unsupported inputs and nine altered records. The licensed comparison remains open.",
            "O05": "The rc.20 and rc.21 synthetic RF checks cover model behavior only. Independent calibrated readings remain pending.",
        }
        for row in rows:
            if row["id"] in changes:
                row["evidence"] += f" {REPO}/blob/main/conformance/evidence/paired-rc19/README.md"
                row["note"] += " " + changes[row["id"]]
        import worker_replay
        date = max(date, worker_replay.check(base,load,digest))
        latest = base/"evidence"/worker_replay.ID
        levels = load(latest/"totals.json")["worker"]
        count = sum("minima" in r for r in load(latest/"arm64/native.json")["cases"].values())
        update = {
            "X03": (f"With only the worker requesting shorter slices, two moving peers scored {summary('tier0')} "
                    f"With eight more fixed peers the score was {summary('tier2')} "
                    "Both use the prior rc.21 default misses as the baseline."),
            "W05": "The Windows archive and executable matched their published digests. This test covers the portable version command.",
            "U02": f"On Linux ARM64, {count}/100 direct examples passed two cycles of work, depth and heap boundary tests after ordering symbolic traversal.",
            "U03": "The ARM64 host refused namespace setup. Isolation failed closed and remains unqualified there.",
            "V03": "The Windows x64 portable replay does not qualify a signed installer.",
            "X02": "Native rc.22 reference comparisons use the retained exports. They cover 124 expressions per platform."
        }
        for row in rows:
            if row["id"] in update:
                row["evidence"] += f" {REPO}/blob/main/conformance/evidence/worker-rc21/README.md"
                row["note"] += " " + update[row["id"]]
        import scan_replay
        date = max(date, scan_replay.check(base,load,digest))
        latest = base/"evidence"/scan_replay.ID
        levels = load(latest/"totals.json")["worker"]
        update = {
            "X03": (f"Linux rc.23 with two moving peers scored {summary('tier0')} "
                    f"With eight additional fixed peers it scored {summary('tier2')} "
                    "Both comparisons track every prior rc.21 worker miss."),
            "U02": "The two rc.23 Linux x86-64 hosts each checked 124 cases at five exact limits and 1,240 one-unit refusals. ARM64 retested work, depth and heap on 100 commands. Linux rc.24 exercised 600 deficits across 100 isolated examples.",
            "U03": "Linux rc.24 corrected 36 false success statuses. All 56 examples with file grants failed with empty stdout when access was withheld.",
            "V02": "The macOS arm64 preview passed the signed archive, executable format and component inventory checks. Apple qualification is pending.",
            "V03": "The Windows x64 preview passed the signed archive and executable format checks. Its project signature does not establish Authenticode trust.",
            "W02": "The rc.23 statistical control reproduced seven values from the raw readings. Participant evidence remains open.",
            "W03": "The rc.23 design control reproduced eleven reference values. Independent engineer observation remains open.",
            "W05": "Both Linux hosts replayed installation, rollback and reinstallation. Two external workflows still need records.",
            "H05": "Three Linux runs replayed 38 exact results each. The licensed comparison is pending.",
            "O05": "The simulated RF sweep matched the retained MATLAB export at three resistance values. Calibrated observations are pending.",
            "X02": "Three rc.23 Linux runs and the corrected rc.24 build each passed 496 comparisons with retained exports. Both x86-64 hosts also ran the same cases at the measured limits.",
            "X05": "The rc.23 evidence manifest binds the measurement packets, native comparisons and release archive inventory. Independent review remains open."
        }
        for row in rows:
            if row["id"] in update:
                row["evidence"] += f" {REPO}/blob/main/conformance/evidence/stream-rc23/README.md"
                row["note"] += " " + update[row["id"]]
        import status_replay
        date = max(date, status_replay.check(base,load,digest))
        current = load(base/"evidence"/status_replay.ID/"windows.json")["summary"]
        def status(level):
            values=current[level]
            return ("{passed}/648 passed, {cleared} earlier misses cleared, {repeated} repeated, {new} new misses, "
                    "{pending} pending").format(**values)
        update={
            "X03": f"Linux rc.24 with two moving peers, {status('tier0')}. With eight additional fixed peers, {status('tier2')}.",
            "X02": "Three native rc.24 builds and four browser runs passed 3,472 comparisons across 124 cases and four retained reference exports.",
            "U02": "Eight ARM64 refusals and recoveries passed on each of CLI, MCP and session. Notebook and Studio accepted the input limit, refused sensitive and oversize inputs and recovered at both widths. Studio also checked the eight-item sweep limit.",
            "U03": "ARM64 verified 14 permission refusals, scoped export and recovery with synthetic data. Each web worker cleared a prior binding in a fresh evaluation at 390 and 1280 pixels. This is a scoped check of worker state.",
            "H05": "The rc.24 ARM64 and x86-64 records matched on all 38 symbolic outputs.",
            "O05": "The rc.24 ARM64 simulated sweep matched the retained MATLAB export. Field evidence remains pending.",
            "W02": "Seven numerical controls passed on rc.24 ARM64. Participant evidence is outstanding.",
            "W03": "Eleven design values passed on rc.24 ARM64. Independent replay by an engineer is outstanding.",
            "W05": "The rc.24 controls and four browser runs do not replace the two remaining external records.",
            "V03": "A Windows AMD64 rc.24 build matched all 124 Linux answers, passed 300 budget refusals and declined unsupported isolation. Signed installer validation remains open.",
            "X05": "The rc.24 record separates measured, missing and displaced latency results."
        }
        for row in rows:
            if row["id"] in update:
                row["evidence"] += f" {REPO}/blob/main/conformance/evidence/latency-rc24/README.md"
                row["note"] += " " + update[row["id"]]
        import requests_replay
        date = max(date, requests_replay.check(base,load,digest))
        current = load(base/"evidence"/requests_replay.ID/"windows.json")["summary"]
        def status(level):
            values=current[level]
            return ("{passed}/648 passed, {cleared} earlier misses cleared, {repeated} repeated, {new} new misses, "
                    "{pending} pending").format(**values)
        update={
            "X03": f"Linux rc.25 with two moving peers, {status('tier0')}. With eight additional fixed peers, {status('tier2')}.",
            "X02": "Four native rc.25 builds and four browser runs passed 3,968 comparisons across 124 cases and four retained reference exports.",
            "V02": "The ad hoc Apple Silicon rc.25 build passed 124 numerical and 38 symbolic checks, isolation and budget tests. The Intel build passed architecture and ad hoc signature checks only. Intel execution and trusted Apple distribution remain open.",
            "U02": "Tested work, depth and heap limits for 100 command examples on each of ARM64 and isolated x86-64. Notebook and Studio repeated eight error and recovery checks twice at each width. Eight ARM64 refusals and recoveries passed on each of CLI, MCP and session. Notebook and Studio accepted the input limit, refused sensitive and oversize inputs and recovered at both widths. Studio also checked the eight-item sweep limit.",
            "U03": "Linux tested file withholding for 56 commands. ARM64 verified 14 permission refusals, scoped export and recovery with synthetic data. Each web worker cleared a prior binding in a fresh evaluation at 390 and 1280 pixels. This is a scoped check of worker state.",
            "H05": "The rc.25 ARM64 and x86-64 records matched on all 38 symbolic outputs.",
            "O05": "The rc.25 ARM64 simulated sweep matched the retained MATLAB export. Field evidence remains pending.",
            "W02": "Seven numerical controls passed on rc.25 ARM64. Participant evidence is outstanding.",
            "W03": "Eleven design values passed on rc.25 ARM64. Independent replay by an engineer is outstanding.",
            "W05": "The rc.25 controls and four browser runs do not replace the two remaining external records.",
            "V03": "A Windows AMD64 rc.25 build matched all 124 Linux answers, passed 300 budget refusals and declined unsupported isolation. Signed installer validation remains open.",
            "X05": "The rc.25 record separates measured, missing and displaced latency results."
        }
        for row in rows:
            if row["id"] in update:
                row["evidence"] += f" {REPO}/blob/main/conformance/evidence/typed-rc25/README.md"
                row["note"] += " " + update[row["id"]]
        partial.append((session_replay.ID,[r.copy() for r in rows],2))
        for row in rows:
            if row["credit"]:
                row["note"] = (f'Verified on {origins[row["id"]]}. ' + row["note"]).strip()
        latest = formatting.VERSION
        fresh = sum(v in (latest, f"performance-{latest}") for v in origins.values())
        studio = sum(v.startswith("studio-") for v in origins.values())
        companions = sum(v.startswith(("batch-", "certify-", "migrate-")) for v in origins.values())
        notebooks = sum(v.startswith("notebook-history-") for v in origins.values())
        hardware = sum(v == devices.ID for v in origins.values())
        inventories = sum(v == inventory.ID for v in origins.values())
        older = tally(rows)[0] - fresh - studio - companions - notebooks - hardware - inventories - 6
        coverage = (f"{fresh} workflow{'' if fresh == 1 else 's'} passed on {latest}. "
                    f'{studio} additional workflows passed in Studio. '
                    f'{notebooks} workflow passed in Notebook with offline replay. '
                    f'{companions} workflows passed with Rust companions. '
                    f'{hardware} workflow passed across CPU, Metal, WebGPU and CUDA. '
                    f'{inventories} criterion covers the versioned inventory. '
                    f'One research workflow passed on two hosts with Lean. Two checks cover the build review and recovery. One covers published offline installers. Two match the RF Toolbox and Simulink references. '
                    f'{older} retain earlier evidence and await a new run. Each workflow counts once.')
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    n, count, percent = tally(rows)
    root = f"{REPO}/tree/main/conformance"
    out = [
        "# JMax completion tracker", "",
        f'**{percent} verified** · {n} of {count} criteria · {count-n} remaining · {date}', "",
        "[Interactive dashboard](./dashboard.html) · [Remaining work](#remaining-work) · [Blueprint](./blueprint.md) · [Download CSV](./completion.csv) · "
        f"[Scope and evidence]({root}) · [Reproduce numerical comparisons]({REPO}/tree/main/examples/conformance)", "",
        "Each row below counts five equally weighted outcomes. Select a workstream to see its tests and evidence. "
        "Open means that acceptance has yet to be demonstrated. Existing code can still have open criteria. "
        "A library check earns credit only for the library behavior it names.", "",
        coverage, "",
        "The [native preview 15 report](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/release-rc15/README.md) "
        "covers isolated execution, performance and documentation. The [archived inventory](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/session-rc15/catalog.csv) "
        f"has evidence for {queue['covered']} of 438 blocks ({100*queue['covered']/438:.1f}%). "
        f"The {len(queue['pending'])} outstanding blocks belong to W05. This count is separate from acceptance credit.", "",
        "[Linux square preview](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.18) · "
        "[Linux and assistant evidence](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/square-rc18). "
        "With Linux scheduling, rc.18 passed 216/216 original, 216/216 alternate and 216/216 all-new latency comparisons. The assistant notebook tool matched 124 responses on each host.", "",
        "[Startup and browser measurements](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/startup-rc18) · Startup-only placement passed the three previously missed windows. The full studies scored 209/216 original, 211/216 alternate and 196/216 all-new. Other misses remain under heavy load.", "",
        "[Linux latency by window](./latency.html) · " + timing, "",
        *remaining_work(rows,queue["pending"]),
        *history(base, (meta["version"], baseline), partial), "",
        "[Run the radio study](https://charlot-lang.dev/notebook/?example=window) · "
        "[Replay proof notebooks](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/certified) · "
        "[Run parallel notebooks](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/parallel) · "
        "[Compatibility inventory](./inventory.html) · "
        "[Train a delivery model](./accelerators.html) · "
        "[Compare interactive performance](./parity.md#interactive-performance) · "
        "[Migrate a study](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/migration) · "
        "[Restore a shared notebook](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/history) · "
        "[Debug a radio budget](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/debugger) · "
        "[Replay Studio recovery](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/studio-access) · "
        "[Replay the assistant benchmark](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/assistant) · "
        "[Open the Studio project study](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/project-editor) · "
        "[Reproduce the formatting study](https://github.com/openIE-dev/jmax/tree/v0.1.33/examples/conformance/development/format) · "
        "[Run the 0.1.32 recovery checks](https://github.com/openIE-dev/jmax/tree/v0.1.32/examples/conformance/development/exceptions) · "
        "[Iteration and method rules](./iteration.md) · [Review the original loop failures](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/loops)", "",
        "## Delivery phases", "", "| Phase | Verified | Progress |", "|---|---:|---:|"
    ]
    for i, name in enumerate(STAGES,1):
        a,b,p = tally([r for r in rows if r["phase"] == i])
        out.append(f"| {i} · {name} | {a}/{b} | {p} |")
    out += ["", "## Workstreams", "", "| Area | Reference | Verified | Progress |", "|---|---|---:|---:|"]
    tag = meta["web"][:12]
    labels = {"composition-0.2.0.json":"Dispatch and timing samples", "composition-0.2.0.log":"Julia and package checks",
              "bridge-0.1.0.json":"Cross-language results", "bridge-0.1.0.log":"Ownership and platform checks",
              "packages-0.1.0.json":"Package locks and bundles", "packages-0.1.0.log":"Platform and signature checks",
              f"learn-{tag}.json": "Fits and predictions", f"learn-{tag}.log": "Independent comparisons",
              f"web-{tag}.txt": "Candidate tests", f"live-{tag}.txt": "Production tests",
              f"site-{tag}.log": "Deployed files"}

    if "profile_web" in meta:
        build = meta["profile_web"][:12]
        labels.update({f"profile-{build}.json": "Cell measurements",
                       f"profile-{build}.log": "Kernel and trace checks",
                       f"web-{build}.txt": "Candidate tests", f"live-{build}.txt": "Production tests",
                       f"site-{build}.log": "Deployed files"})

    labels.update(study_labels)
    labels[f"{REPO}/blob/main/conformance/evidence/typed-rc25/README.md"] = "Linux rc.25 paired windows and session limits"
    labels[f"{REPO}/blob/main/conformance/evidence/latency-rc24/README.md"] = "Linux rc.24 window changes and live worker checks"
    labels[f"{REPO}/blob/main/conformance/evidence/stream-rc23/README.md"] = "Linux rc.23 latency, budgets and native replay"
    labels[f"{REPO}/blob/main/conformance/evidence/worker-rc21/README.md"] = "Windows replay, ARM64 limits and Linux contention"
    labels[f"{REPO}/blob/main/conformance/evidence/paired-rc19/README.md"] = "Matrix work limits, paired scheduling and reference results"
    labels[f"{REPO}/blob/main/conformance/evidence/fair-rc18/README.md"] = "CPU contention, project and numerical checks"
    labels[f"{REPO}/blob/main/conformance/evidence/startup-rc18/README.md"] = "Startup, browser and assistant checks"
    labels[f"{REPO}/blob/main/conformance/evidence/square-rc18/README.md"] = "Linux latency and assistant notebook grants"
    labels[f"{REPO}/blob/main/conformance/evidence/session-rc17/README.md"] = "Session latency and combined limits"
    labels[f"{REPO}/blob/main/conformance/evidence/pressure-rc16/README.md"] = "Sustained latency and notebook limits"
    labels[f"{REPO}/blob/main/conformance/evidence/latency-rc16/README.md"] = "Linux range results"
    labels[f"{REPO}/blob/main/conformance/evidence/session-rc15/README.md"] = "Reference studies and shared sessions"
    labels[f"{REPO}/blob/main/conformance/evidence/replay-rc15/README.md"] = "Linux startup and workflow replay"

    for row in rows:
        for url in row["evidence"].split():
            if "/evidence/release-rc" in url and url.endswith("/README.md"):
                number = url.split("/")[-2].removeprefix("release-rc")
                if number.isdigit():
                    labels[url] = f"Native rc.{number} report"

    def proof_link(url):
        if url in labels:
            return f"[{labels[url]}]({url})"
        file = url.rsplit("/", 1)[-1].split("#", 1)[0]
        if "/limits-v1/" in url or "/isolation-v1/" in url or "/manual-v1/" in url or "/engineer-v1/" in url:
            return f"[{file}]({url})"
        if f"/{inventory.ID}/" in url:
            return f"[{inventory.LABELS[file]}]({url})"
        if f"/{devices.ID}/" in url:
            return f"[{devices.LABELS[file]}]({url})"
        if f"/{perf.ID}/" in url:
            return f"[{perf.LABELS[file]}]({url})"
        if f"/{migration.ID}/" in url:
            return f"[{migration.LABELS[file]}]({url})"
        if f"/{notebook_log.ID}/" in url:
            return f"[{notebook_log.LABELS[file]}]({url})"
        if f"/{debugger.ID}/" in url:
            return f"[{debugger.LABELS[file]}]({url})"
        return f"[{labels.get(file, file)}]({url})"

    sections = []
    for t in plan:
        code = t["id"]
        group = [r for r in rows if r["id"][0]==code]
        a,b,p = tally(group)
        out.append(f'| [{code} · {t["area"]}](#track-{code.lower()}) | {t["reference"]} | {a}/{b} | {p} |')
        deps = ", ".join(f"[{x}](#track-{x.lower()})" for x in t["uses"]) or "None"
        sections += ["", f'<a id="track-{code.lower()}"></a>', "", f'### {code} · {t["area"]} — {p}', "",
                     f'Phase {t["phase"]} · Inputs from {deps} · [All workstreams](#workstreams)', ""]
        for r in group:
            proofs = " ".join(proof_link(url) for url in r["evidence"].split())
            state = r["state"].capitalize()
            sections.append(f'- **{r["id"]} · {state} · {r["completion"]}** — {r["criterion"]} {r["note"]} {proofs}'.rstrip())
    out += ["", "## Acceptance criteria", ""] + sections
    payload = json.dumps(dict(rows=rows, phases=STAGES, labels=labels, version=meta["version"], date=date, coverage=coverage),
                         ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    template = (base / "dashboard.html").read_text()
    require(template.count("__DATA__") == 1, "Missing dashboard data marker")
    latency = (base.parent / "examples/conformance/typed-rc25/windows.html").read_text()
    require(latency.count("__DATA__") == 1, "Missing latency data marker")
    panels = {k:v for k,v in load(base/"evidence/paired-rc19/totals.json").items() if k in ("panels","local20","experiment")}
    panels["worker"] = load(base/"evidence/worker-rc21/totals.json")["worker"]
    panels["stream"] = load(base/"evidence/stream-rc23/totals.json")["worker"]
    panels["status"]=load(base/"evidence/latency-rc24/totals.json")["worker"]
    folder=base/"evidence/typed-rc25"
    status=load(folder/"windows.json")
    complete=not any(result["pending"] for result in status["summary"].values())
    if complete:
        panels["typed"]=load(folder/"totals.json")["worker"]
    option='<option value="typed">rc.25 · typed reports</option>' if complete else ''
    followup=json.dumps(status, separators=(",",":")).replace("<",r"\u003c")
    latency=latency.replace("__OPTION__",option).replace("__FOLLOWUP__",followup)
    timing_data = json.dumps(panels, separators=(",", ":")).replace("<", r"\u003c")
    return {"completion.md":"\n".join(out)+"\n", "completion.csv":buf.getvalue(),
            "dashboard.html":template.replace("__DATA__",payload),
            "latency.html":latency.replace("__DATA__",timing_data)}


if __name__ == "__main__":
    for name, content in render().items():
        target = BASE.parent / "docs" / "src" / "reference" / name
        if "--check" in sys.argv:
            require(target.read_text()==content, f"Stale output {name}")
        else:
            target.write_text(content)
    print(render()["completion.md"].splitlines()[2])

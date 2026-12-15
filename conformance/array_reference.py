"""Replay the B04 evidence with the same public verifier used on the native binaries."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import re

source = Path(__file__).resolve().parents[1] / "examples" / "arrays"
spec = spec_from_file_location("array_verifier", source / "verify.py")
verify = module_from_spec(spec)
spec.loader.exec_module(verify)


def validate_arrays(base, meta, logs, load, digest):
    check = verify.check
    version = meta["version"]
    path = base / "evidence" / version
    lines = logs["arrays.log"]
    for key in ("rust", "web", "release"):
        check(re.fullmatch("[a-f0-9]{40}", meta[key]), "Missing array build identity")
    check(lines[:4] == ["Rust " + meta["rust"], "Web revision " + meta["web"],
                        "Public " + meta["release"], meta["wasm"] + "  jmax_wasm_bg.wasm"],
          "Mismatched array build")
    for name in ("bands.jm", "reference.jl", "reference.csv", "verify.py"):
        check(digest(source / name) + "  examples/arrays/" + name in lines, "Array study changed")
    if version in ("0.1.20", "0.1.21", "0.1.22", "0.1.23", "0.1.24", "0.1.25", "0.1.26", "0.1.27", "0.1.28", "0.1.29", "0.1.30", "0.1.31"):
        replay = source / f"verify_0{version.split('.')[-1]}.py"
        check(replay.read_bytes() == (source / "verify.py").read_bytes().replace(b"0.1.18", version.encode())
              and digest(replay) + "  examples/arrays/" + replay.name in lines, "Array replay changed")
    if version == "0.1.19":
        replay = source / "verify_019.py"
        check(replay.read_bytes() == (source / "verify.py").read_bytes().replace(b"0.1.18", b"0.1.19")
              and digest(replay) + "  examples/arrays/verify_019.py" in lines, "Array replay changed")
        script = "examples/conformance/development/indexed-writes/verify_writes.py"
        writes = [digest(source.parents[1] / script) + "  " + script]
    targets = ["x86_64-unknown-linux-gnu", "aarch64-unknown-linux-gnu", "aarch64-apple-darwin",
               "x86_64-apple-darwin", "x86_64-pc-windows-msvc"]
    binaries = set()
    for target in targets:
        archive = f"  jmax-{version}-{target}" + (".zip" if "windows" in target else ".tar.gz")
        matches = [s for s in logs["SHA256SUMS"] if s.endswith(archive)]
        check(len(matches)==1 and matches[0] in lines and matches[0] in logs["download-revision.log"],
              "Missing public array archive")
        prefix = target + " PASS 47 array scripts against Julia, 19 rejections "
        hashes = [s[len(prefix):] for s in lines if s.startswith(prefix)]
        check(len(hashes)==1 and re.fullmatch("[a-f0-9]{64}", hashes[0]), "Missing array binary")
        if target == targets[0]:
            check(logs["payload.log"] == [hashes[0]+"  jmax", matches[0]], "Wrong array payload")
        if version == "0.1.19":
            writes.append(target + " PASS four invalid writes and scalar update in script and notebook " + hashes[0])
        binaries.add(hashes[0])
    check(len(binaries)==5, "Duplicate array binary")
    tag = meta["web"][:12]
    check("PASS " + meta["wasm"] + " https://charlot-lang.dev/wasm/jmax_wasm_bg.wasm" in logs[f"site-{tag}.log"],
          "Unpublished array kernel")
    if version == "0.1.19":
        check(logs.get("writes.log") == writes, "Assignment checks do not match the tested binaries")
        for stage in ("web", "live"):
            for width in ("390", "1350"):
                line = "Unsupported writes rejected and simple assignment recovered PASS " + width
                check(logs[f"{stage}-{tag}.txt"].count(line) == 1, "Missing assignment recovery")
    reference = verify.references()
    check(len(reference)==53 and len(verify.script_cases())==47 and len(verify.INVALID)==19,
          "Array case inventory changed")
    for surface in ("native", "wasm"):
        verify.validate(load(path / f"arrays-{surface}.json"), reference)
    studies = load(path / "arrays-browser.json")
    check(set(studies)=={"web-390","web-1350","live-390","live-1350"}, "Missing receiver viewport")
    for name, study in studies.items():
        stage, width = name.split("-")
        report = logs[f"{stage}-{tag}.txt"]
        marker = f"PASS arrays {width} receiver cube, axis swap, slice bounds, CSV coordinates and JSON exports"
        check(report.count(marker)==1 and study["kernel"]==meta["kernel"]
              and "Kernel URL revision PASS "+meta["kernel"] in report, "Wrong Studio array build")
        exported = study["captures"]
        check(set(exported)=={"calibrated","power","above","band_average","station_first","last_station","selected"},
              "Incomplete receiver study")
        for key, item in exported.items():
            check(item["name"]==key and item["type"]=="ndarray" and item["array"]==reference[key],
                  "Receiver export differs from Julia")
        csv = study["csv"].splitlines()
        check(len(csv)==25 and csv[0]=="axis_0,axis_1,axis_2,value", "Receiver CSV header or length")
        for i, line in enumerate(csv[1:]):
            fields = line.split(",")
            check(list(map(int,fields[:-1]))==[i%3,i//3%4,i//12]
                  and float(fields[-1])==reference["calibrated"]["values"][i], "Receiver CSV coordinate mismatch")


def validate_updates(base, meta, logs, load, digest):
    check = verify.check
    version = meta["version"]
    check(version in ("0.1.20", "0.1.21", "0.1.22", "0.1.23", "0.1.24", "0.1.25", "0.1.26", "0.1.27", "0.1.28", "0.1.29", "0.1.30", "0.1.31"), "Unreviewed indexed assignment release")
    path = base / "evidence" / version
    lines = logs["arrays.log"]
    for name in ("updates.jl", "updates.m", "updates.txt", "repair.jm", "verify_writes.py"):
        check(digest(source / name) + "  examples/arrays/" + name in lines, "Mutation study changed")
    check(logs["comparisons.txt"] == (source / "updates.txt").read_text().splitlines(),
          "Mutation reference changed")
    script = source / "verify_writes.py"
    if version in ("0.1.21", "0.1.22", "0.1.23", "0.1.24", "0.1.25", "0.1.26", "0.1.27", "0.1.28", "0.1.29", "0.1.30", "0.1.31"):
        expected = script.read_bytes().replace(b"0.1.20", version.encode())
        script = source / f"verify_writes_0{version.split('.')[-1]}.py"
        check(script.read_bytes() == expected, "Update replay changed")
    writes = [digest(script) + "  examples/arrays/" + script.name]
    for target in ("x86_64-unknown-linux-gnu", "aarch64-unknown-linux-gnu", "aarch64-apple-darwin",
                   "x86_64-apple-darwin", "x86_64-pc-windows-msvc"):
        binary = next(row.split()[-1] for row in lines if row.startswith(target+" PASS 47 array scripts"))
        writes.append(target+" PASS 9 mutation studies, 12 invalid writes, 3 function updates "+binary)
    check(logs.get("writes.log") == writes, "Mutation receipts differ from tested binaries")
    spec = spec_from_file_location("updates", script)
    updates = module_from_spec(spec)
    spec.loader.exec_module(updates)
    check(len(updates.scripts()) == 9 and len(updates.INVALID) == 12, "Mutation inventory changed")
    reference = updates.references()
    check(reference["snapshot"] == [1,2,3,1,8,3] and reference["live"] == [1,8,3,1,8,3],
          "Mutation iteration reference changed")
    for engine in ("native", "wasm"):
        updates.validate(load(path / f"mutation-{engine}.json"))
    reports = load(path / "mutation-browser.json")
    check(set(reports) == {"web-390","live-390","web-1350","live-1350"}, "Missing repair capture")
    for name, row in reports.items():
        stage, width = name.split("-")
        log = logs[f'{stage}-{meta["web"][:12]}.txt']
        check(log.count("Indexed, compound and slice writes, invalid target rejection and recovery PASS "+width)==1
              and log.count(f"PASS repair {width} receiver corrections, shared window, original snapshot and delta")==1
              and row["kernel"] == meta["kernel"], "Missing repair check")
        captures = row["repaired"]
        check(set(captures)=={"power","corrected","delta","second","original"}, "Incomplete repair exports")
        for field, capture in captures.items():
            dims = [4] if field == "second" else [2,4]
            expected = reference["corrected" if field=="power" else field]
            check(capture["name"] == field and capture["type"]=="ndarray" and
                  capture["array"] == dict(ndims=len(dims),shape=dims,order="column-major",values=expected),
                  "Receiver repair differs from Julia")


def validate_stations(base, meta, logs, load, digest):
    check = verify.check
    check(meta["version"] in ("0.1.21", "0.1.22", "0.1.23", "0.1.24", "0.1.25", "0.1.26", "0.1.27", "0.1.28", "0.1.29", "0.1.30", "0.1.31"), "Unreviewed telemetry release")
    path = base / "evidence" / meta["version"]
    folder = source.parent / "stations"
    files = ("readings.csv", "stations.csv", "reference.R", "reference.txt")
    expected = [digest(folder / name) + "  " + name for name in files]
    reference = (folder / "reference.txt").read_text().splitlines()
    check(logs["station-r.log"] == expected + reference, "R reference or station inputs changed")
    names = sorted((*files, "README.md", "stations.jm", "verify_stations.py"))
    script = folder / "verify_stations.py"
    if meta["version"] in ("0.1.22", "0.1.23", "0.1.24", "0.1.25", "0.1.26", "0.1.27", "0.1.28", "0.1.29", "0.1.30", "0.1.31"):
        expected = script.read_bytes().replace(b"0.1.21", b"0.1.22")
        script = folder / "verify_stations_022.py"
        check(script.read_bytes() == expected, "Station replay changed")
        names = sorted([*names, script.name])
    if meta["version"] in ("0.1.23", "0.1.24", "0.1.25", "0.1.26", "0.1.27", "0.1.28", "0.1.29", "0.1.30", "0.1.31"):
        expected = script.read_bytes().replace(b"0.1.22", b"0.1.23")
        script = folder / "verify_stations_023.py"
        check(script.read_bytes() == expected, "Station replay changed")
        names = sorted([*names, script.name])
    if meta["version"] in ("0.1.24", "0.1.25", "0.1.26", "0.1.27", "0.1.28", "0.1.29", "0.1.30", "0.1.31"):
        expected = script.read_bytes().replace(b"0.1.23", b"0.1.24")
        script = folder / "verify_stations_024.py"
        check(script.read_bytes() == expected, "Station replay changed")
        names = sorted([*names, script.name])
    if meta["version"] in ("0.1.25", "0.1.26", "0.1.27", "0.1.28", "0.1.29", "0.1.30", "0.1.31"):
        expected = script.read_bytes().replace(b"0.1.24", b"0.1.25")
        script = folder / "verify_stations_025.py"
        check(script.read_bytes() == expected, "Station replay changed")
        names = sorted([*names, script.name])
    if meta["version"] in ("0.1.26", "0.1.27", "0.1.28", "0.1.29", "0.1.30", "0.1.31"):
        expected = script.read_bytes().replace(b"0.1.25", b"0.1.26")
        script = folder / "verify_stations_026.py"
        check(script.read_bytes() == expected, "Station replay changed")
        names = sorted([*names, script.name])
    if meta["version"] in ("0.1.27", "0.1.28", "0.1.29", "0.1.30", "0.1.31"):
        expected = script.read_bytes().replace(b"0.1.26", b"0.1.27")
        script = folder / "verify_stations_027.py"
        check(script.read_bytes() == expected, "Station replay changed")
        names = sorted([*names, script.name])
    if meta["version"] in ("0.1.28", "0.1.29", "0.1.30", "0.1.31"):
        expected = script.read_bytes().replace(b"0.1.27", b"0.1.28")
        script = folder / "verify_stations_028.py"
        check(script.read_bytes() == expected, "Station replay changed")
        names = sorted([*names, script.name])
    if meta["version"] in ("0.1.29", "0.1.30", "0.1.31"):
        expected = script.read_bytes().replace(b"0.1.28", b"0.1.29")
        script = folder / "verify_stations_029.py"
        check(script.read_bytes() == expected, "Station replay changed")
        names = sorted([*names, script.name])
    if meta["version"] in ("0.1.30", "0.1.31"):
        expected = script.read_bytes().replace(b"0.1.29", b"0.1.30")
        script = folder / "verify_stations_030.py"
        check(script.read_bytes() == expected, "Station replay changed")
        names = sorted([*names, script.name])
    if meta["version"] == "0.1.31":
        expected = script.read_bytes().replace(b"0.1.30", b"0.1.31")
        script = folder / "verify_stations_031.py"
        check(script.read_bytes() == expected, "Station replay changed")
        names = sorted([*names, script.name])
    receipts = [digest(folder / name) + "  examples/stations/" + name for name in names]
    for target in ("x86_64-unknown-linux-gnu", "aarch64-unknown-linux-gnu", "aarch64-apple-darwin",
                   "x86_64-apple-darwin", "x86_64-pc-windows-msvc"):
        binary = next(row.split()[-1] for row in logs["arrays.log"] if row.startswith(target+" PASS 47 array scripts"))
        receipts.append(target+" PASS station telemetry against R, 12 invalid inputs "+binary)
    check(logs["stations.log"] == receipts, "Station study or platform mismatch")
    spec = spec_from_file_location("station_verifier", script)
    study = module_from_spec(spec)
    spec.loader.exec_module(study)
    check(len(study.INVALID) == 12, "Station rejection coverage changed")
    for mode in ("native", "wasm"):
        study.validate(load(path / f"station-{mode}.json"))
    captures = load(path / "station-browser.json")
    check(set(captures) == {"web-390", "web-1350", "live-390", "live-1350"}, "Missing station viewport")
    for name, report in captures.items():
        stage, width = name.split("-")
        log = logs[f'{stage}-{meta["web"][:12]}.txt']
        marker = f"PASS telemetry {width} dates, levels, joins, windows, pivot and exports"
        check(log.count(marker) == 1 and report["kernel"] == meta["kernel"], "Station browser build mismatch")
        study.validate_tables(report["telemetry"], report["files"])


def validate_exchange(base, meta, logs, load, digest):
    """Match the four independent datasets and the five native release executables."""
    check = verify.check
    version = meta["version"]
    check(version in ("0.1.22", "0.1.23", "0.1.24", "0.1.25", "0.1.26", "0.1.27", "0.1.28", "0.1.29", "0.1.30", "0.1.31"), "Unreviewed exchange release")
    folder = source.parent / ("exchange" if version == "0.1.22" else f"exchange_0{version.split('.')[-1]}")
    files = ("README.md", "fixtures.json", "readings.json", "reference.py", "verify_exchange.py")
    lines = [digest(folder / name) + f"  examples/{folder.name}/" + name for name in files]
    check(load(folder / "readings.json") == load(folder / "fixtures.json")["stations"], "Tutorial drift")
    record = load(base / "evidence" / version / "exchange-results.json")
    check(record["version"] == version and record["pyarrow"] == "19.0.1", "Unexpected exchange engine")
    for target in ("x86_64-unknown-linux-gnu", "aarch64-unknown-linux-gnu", "aarch64-apple-darwin",
                   "x86_64-apple-darwin", "x86_64-pc-windows-msvc"):
        binary = next(row.split()[-1] for row in logs["arrays.log"] if row.startswith(target+" PASS 47 array scripts"))
        if target == "x86_64-unknown-linux-gnu":
            check(record["binary"] == binary, "Wrong PyArrow comparison binary")
        lines.append(target+" PASS 3 typed round trips, 21 rejections, recovery and MCP isolation "+binary)
    counts = {"stations":6, "channels":4, "empty":0, "batches":2064}
    lines.extend(f"PASS {case} {size} rows across 16 format pairs" for case,size in counts.items())
    check(logs["exchange.log"] == lines, "Exchange files or platforms differ")
    spec = spec_from_file_location("exchange_verifier", folder / "verify_exchange.py")
    replay = module_from_spec(spec)
    spec.loader.exec_module(replay)
    pairs = replay.expected_pairs()
    check(len(pairs) == 64 and len(set(pairs.values())) == 4 and record["pairs"] == pairs,
          "Exchange values, schema or conversion inventory changed")


def validate_datasets(base, meta, logs, load, digest):
    """Check every coordinate and require the five distinct distribution targets."""
    check = verify.check
    version = meta["version"]
    check(version in ("0.1.23","0.1.24","0.1.25","0.1.26","0.1.27","0.1.28","0.1.29","0.1.30","0.1.31"), "Unreviewed dataset release")
    folder = source.parent / ("datasets" if version == "0.1.23" else f"datasets_0{version.split('.')[-1]}")
    files = ("README.md", "compare.py", "dataset.py", "receiver.json", "reference.R",
             "reference.m", "verify_datasets.py")
    lines = [digest(folder / name) + f"  examples/{folder.name}/" + name for name in files]
    record = load(base / "evidence" / version / "dataset-results.json")
    check(record["version"] == version and record["readers"] == {
        "h5py": "3.13.0", "netCDF4": "1.7.2", "numpy": "2.2.4",
        "rdata": "1.0.0", "scipy": "1.15.2"}, "Dataset reader mismatch")
    for target in ("x86_64-unknown-linux-gnu", "aarch64-unknown-linux-gnu", "aarch64-apple-darwin",
                   "x86_64-apple-darwin", "x86_64-pc-windows-msvc"):
        binary = next(row.split()[-1] for row in logs["arrays.log"] if row.startswith(target+" PASS 47 array scripts"))
        if target == "x86_64-unknown-linux-gnu":
            check(record["binary"] == binary, "Dataset comparison binary mismatch")
        lines.append(target+" PASS 5 dataset formats, JMax script, 11 rejections and MCP isolation "+binary)
    lines.extend(["PASS 45 dataset conversions, 2880 exact coordinates", "R version 4.5.2 (2025-10-31)",
                  "PASS RDS dimensions, double storage and all values",
                  "PASS RData matches RDS by array name, type, dimensions and coordinates", "11.1.0",
                  "PASS Octave MAT and HDF5 shape and coordinates"])
    check([line.rstrip() for line in logs["datasets.log"]] == lines, "Dataset platform or source mismatch")
    spec = spec_from_file_location("dataset_verifier", folder / "verify_datasets.py")
    replay = module_from_spec(spec)
    spec.loader.exec_module(replay)
    expected = {f"{src}/{ext}":replay.expected_arrays() for src in replay.SOURCES for ext in replay.FORMATS}
    check(len(expected) == 45 and record["pairs"] == expected, "Dataset axes, values or pair inventory changed")


def validate_queries(base, meta, logs, load, digest):
    """Reconcile all per-query records with the prior SQLite reference."""
    check = verify.check
    version = meta["version"]
    check(version in ("0.1.24", "0.1.25", "0.1.26", "0.1.27", "0.1.28", "0.1.29", "0.1.30", "0.1.31"), "Streaming release not reviewed")
    folder = source.parent / ("streaming" if version == "0.1.24" else f"streaming_0{version.split('.')[-1]}")
    original = source.parent / "conformance/development/streaming"
    files = ("README.md", "full.json", "measure.py", "power.csv", "power.schema.json",
             "small.json", "stream.py", "verify_query.py")
    lines = [digest(folder/name)+f"  examples/{folder.name}/"+name for name in files]
    for name in ("stream.py", "small.json", "full.json"):
        check(digest(folder/name) == digest(original/name), "Streaming SQLite reference changed")
    record = load(base / "evidence" / version / "query-results.json")
    cap = 128*1024**2
    check(record["version"] == version and record["platform"] == "Linux x86_64"
          and record["limit_bytes"] == cap, "Streaming version, platform or memory cap mismatch")
    for target in ("x86_64-unknown-linux-gnu", "aarch64-unknown-linux-gnu", "aarch64-apple-darwin",
                   "x86_64-apple-darwin", "x86_64-pc-windows-msvc"):
        binary = next(row.split()[-1] for row in logs["arrays.log"] if row.startswith(target+" PASS 47 array scripts"))
        if target == "x86_64-unknown-linux-gnu":
            check(record["binary"] == binary, "Streaming measurement binary mismatch")
        lines.append(target+" PASS 5 query cases, 11 rejections, metadata and MCP isolation "+binary)
    inputs = record["inputs"]
    check(set(inputs) == {"small","full"}, "Streaming case inventory mismatch")
    for name, rows in (("small",8192), ("full",524288)):
        case = inputs[name]
        ref = load(original/(name+".json"))
        check(case["rows"] == ref["rows"] == rows and case["bytes"] == ref["bytes"]
              and case["sqlite"] == ref["sqlite"], "Streaming fixture or engine mismatch")
        check((case["bytes"] > 4*cap) == (name == "full"), "Streaming size control failed")
        check(set(case["queries"]) == set(ref["expected"]) == set(ref["queries"])
              and len(case["queries"]) == 5, "Streaming query inventory changed")
        for key, sql in ref["queries"].items():
            result = case["queries"][key]
            peak = result["peak_rss_kib"]
            check(type(peak) is int and 0 < peak*1024 <= cap, "Streaming RSS outside budget")
            check(result["columns"] == sql.split(" FROM ")[0].removeprefix("SELECT ").split(", "),
                  "Streaming projection mismatch")
            check({k:result[k] for k in ("count","sha256")} == ref["expected"][key],
                  "Streaming SQLite count, order or values mismatch")
            lines.append(f"PASS {name} {key} {result['count']} {peak} KiB")
    lines.append("PASS 10 SQLite comparisons under 128 MiB address-space limit")
    check(logs["queries.log"] == lines, "Streaming receipts or platform mismatch")


def validate_inference(base, meta, logs, load, digest):
    """Recompute the comparison from versioned R controls and native outputs."""
    check = verify.check
    version = meta["version"]
    check(version in ("0.1.25", "0.1.26", "0.1.27", "0.1.28", "0.1.29", "0.1.30", "0.1.31"), "Inference release not reviewed")
    folder = source.parent / ("inference" if version == "0.1.25" else f"inference_0{version.split('.')[-1]}")
    original = source.parent / "conformance/development/inference"
    files = ("README.md", "paired.json", "reference.R", "reference.txt",
             "replicates.R", "resample.py", "verify_inference.py")
    lines = [digest(folder/name)+f"  examples/{folder.name}/"+name for name in files]
    for name in ("reference.R", "reference.txt", "resample.py"):
        check(digest(folder/name) == digest(original/name), "Inference reference changed")
    data = load(base / "evidence" / version / "inference-results.json")
    reference = (original / "reference.txt").read_text()
    check(data["version"] == version and data["indices"] == reference.split()[0] and
          data["replicates"] == "bf295b18b8734e516900c14b8dfbbae257f7214c8d541c787809fe416e5b2a3c",
          "Inference release or bootstrap digest mismatch")
    check(data["results"].keys() == load(folder/"paired.json")["analyses"].keys(),
          "Inference case inventory changed")
    spec = spec_from_file_location("inference_verifier", folder/"verify_inference.py")
    verifier = module_from_spec(spec)
    spec.loader.exec_module(verifier)
    try:
        verifier.verify(data["results"], reference)
    except (ValueError, TypeError, KeyError, IndexError) as exc:
        raise ValueError(f"Inference mismatch against base R: {exc}") from exc
    for target in ("x86_64-unknown-linux-gnu", "aarch64-unknown-linux-gnu", "aarch64-apple-darwin",
                   "x86_64-apple-darwin", "x86_64-pc-windows-msvc"):
        binary = next(row.split()[-1] for row in logs["arrays.log"] if row.startswith(target+" PASS 47 array scripts"))
        if target == "x86_64-unknown-linux-gnu":
            check(data["binary"] == binary, "Inference measurement binary mismatch")
        lines.append(target+" PASS 20 R controls, 98304 draws, 12 rejections and MCP isolation "+binary)
    lines.append("PASS base R 8192 replicate means "+data["replicates"])
    check(logs["inference.log"] == lines, "Inference receipts or platform mismatch")


def validate_models(base, meta, logs, load, digest):
    """Check the R outputs, fitted statistics, HTML tables, and browser replay."""
    check = verify.check
    version = meta["version"]
    check(version in ("0.1.26", "0.1.27", "0.1.28", "0.1.29", "0.1.30", "0.1.31"), "Model release not reviewed")
    folder = source.parent / ("models" if version == "0.1.26" else f"models_0{version.split('.')[-1]}")
    original = source.parent / "conformance/development/models"
    files = ("README.md", "deployment.json", "reference.R", "reference.txt", "render.py", "verify_models.py")
    lines = [digest(folder/name)+f"  examples/{folder.name}/"+name for name in files]
    for name in ("reference.R","reference.txt"):
        check(digest(folder/name) == digest(original/name), "Model reference changed")
    path = base / "evidence" / version
    data = load(path / "models-results.json")
    reference = (original/"reference.txt").read_text()
    check((path/"r-actual.txt").read_text() == reference, "Model reference replay mismatch")
    check(data["version"] == version and data["report"] == digest(path/"report.html"),
          "Model release or HTML hash mismatch")
    spec = spec_from_file_location("model_verifier", folder/"verify_models.py")
    verifier = module_from_spec(spec)
    spec.loader.exec_module(verifier)
    try:
        check(verifier.validate(data["results"],reference)==172,"missing control values")
        verifier.check_report((path/"report.html").read_text(),data["results"])
    except (ValueError, TypeError, KeyError, IndexError) as exc:
        raise ValueError(f"Model mismatch against R or report: {exc}") from exc
    for target in ("x86_64-unknown-linux-gnu", "aarch64-unknown-linux-gnu", "aarch64-apple-darwin",
                   "x86_64-apple-darwin", "x86_64-pc-windows-msvc"):
        binary = next(row.split()[-1] for row in logs["arrays.log"] if row.startswith(target+" PASS 47 array scripts"))
        if target == "x86_64-unknown-linux-gnu":
            check(data["binary"] == binary, "Model measurement binary mismatch")
        lines.append(target+" PASS 19 R controls, 172 values, HTML tables, 24 rejections and recovery "+binary)
    for width in (390,1280):
        lines.append(f"PASS offline Chromium {width} 5 analyses, 4 plots, 198 cells "+data["report"])
    check(logs["models.log"] == lines, "Model platform or rendering mismatch")


def validate_seasonal(base, meta, logs, load, digest):
    """Check training cutoffs, missing rows, actual times, intervals and scores."""
    check = verify.check
    version = meta["version"]
    check(version in ("0.1.27", "0.1.28", "0.1.29", "0.1.30", "0.1.31"), "Seasonal release not reviewed")
    folder = source.parent / ("seasonal" if version == "0.1.27" else f"seasonal_0{version.split('.')[-1]}")
    original = source.parent / "conformance/development/seasonal"
    files = ("README.md","receiver.csv","reference.R","reference.txt","simulate.R","verify_seasonal.py","window.json")
    lines = [digest(folder/name)+f"  examples/{folder.name}/"+name for name in files]
    reference = ("reference.R","simulate.R","receiver.csv","reference.txt")
    for name in reference:
        check(digest(folder/name) == digest(original/name), "Seasonal reference changed")
    path = base / "evidence" / version
    data = load(path / "seasonal-results.json")
    check(data["version"] == version, "Seasonal version mismatch")
    spec = spec_from_file_location("seasonal_verifier", folder/"verify_seasonal.py")
    verifier = module_from_spec(spec)
    spec.loader.exec_module(verifier)
    try:
        verifier.compare(data["runs"])
        last = data["runs"][-1]
        check(load(folder/"window.json")==last["input"],"Seasonal example mismatch")
        verifier.check_svg(last["input"], last["output"], (path/"forecast.svg").read_bytes())
    except (ValueError, TypeError, IndexError, KeyError, AttributeError, SyntaxError) as exc:
        raise ValueError(f"Seasonal mismatch against R or chart: {exc}") from exc
    for target in ("x86_64-unknown-linux-gnu", "aarch64-unknown-linux-gnu", "aarch64-apple-darwin",
                   "x86_64-apple-darwin", "x86_64-pc-windows-msvc"):
        binary = next(row.split()[-1] for row in logs["arrays.log"] if row.startswith(target+" PASS 47 array scripts"))
        if target == "x86_64-unknown-linux-gnu":
            check(data["binary"] == binary, "Seasonal measurement binary mismatch")
        lines.append(target+" PASS 3 seasonal windows, 103 R values, SVG, 16 rejections and 3 legacy models "+binary)
    lines.extend(digest(original/name)+"  "+name for name in reference)
    lines.append("PASS nlme 3.1-168 regenerated 3 forecast windows")
    for width in (390,1280):
        lines.append(f"PASS offline SVG {width} 73 observations, 6 forecasts "+digest(path/"forecast.svg"))
    check(logs["seasonal.log"] == lines, "Seasonal platform or reference mismatch")


def validate_neural(base, meta, logs, load, digest):
    """Bind numerical reports to both adapters and all five released binaries."""
    check = verify.check
    version = meta["version"]
    check(version in ("0.1.28", "0.1.29", "0.1.30", "0.1.31"), "Network release not reviewed")
    folder = source.parent / ("neural" if version == "0.1.28" else f"neural_0{version.split('.')[-1]}")
    original = source.parent / "conformance/development/neural"
    evidence = base / "evidence" / version
    fixtures = {
        "input-20261215.json": "853a384fc69e3a680f4e30bbfc2988370ad1e24838f6fd66afa07d3f845bba98",
        "input-719.json": "6aee43615e3b89be3af225de6d7e0564f46d717ba8a5242044c3398c56c61ab7",
        "reference-20261215.json": "6d3a8e2c880589b84ae3783379dede9ef071cbee3c52330b1e9f854f70bdd7a8",
        "reference-719.json": "598624eded6dcf0217c2ad365afa24af5d8ec038c0aacc2cb4ccb6c76cf6e934",
        "reference.py": "b9481edde6f449c90cabb4c6706a2cc745906c75458c8dba920a8eed629ba159",
    }
    for name, sha in fixtures.items():
        check(digest(folder / name) == digest(original / name) == sha, "Network control changed")
    names = sorted([*fixtures, "README.md", "verify_network.py", "report.py", "render.py"])
    lines = [digest(folder/name)+f"  examples/{folder.name}/"+name for name in names]
    lines.extend(sha+"  "+name for name,sha in fixtures.items())
    spec = spec_from_file_location("network_verifier", folder/"verify_network.py")
    verifier = module_from_spec(spec)
    spec.loader.exec_module(verifier)
    cpus = ("x86_64-unknown-linux-gnu", "aarch64-unknown-linux-gnu", "aarch64-apple-darwin",
            "x86_64-apple-darwin", "x86_64-pc-windows-msvc")
    hardware = {"x86_64-unknown-linux-gnu":"Vulkan", "aarch64-apple-darwin":"Metal"}
    suffix = "comparisons, 2 seeds, split isolation, 14 rejections and no overwrite "
    for target in sorted(cpus):
        binary = next(row.split()[-1] for row in logs["arrays.log"] if row.startswith(target+" PASS 47 array scripts"))
        lines.append(target+" PASS neural CPU 642 "+suffix+binary)
        if target not in hardware:
            continue
        api = hardware[target]
        data = load(evidence/f"neural-{api.lower()}.json")
        try:
            check(data["version"] == version and data["binary"] == binary, "Network binary mismatch")
            check(verifier.validate(data["runs"], True) == data["comparisons"] == 1884, "Network count")
            info = data["runs"][0]["gpu"]["execution"]
            check(info["api"] == api and data["runs"][1]["gpu"]["execution"] == info, "Network adapter mismatch")
            lines.append(target+" "+api+" "+info["adapter"]+" PASS neural CPU+GPU 1884 "+suffix+binary)
        except (ValueError, TypeError, IndexError, KeyError, AttributeError) as exc:
            raise ValueError(f"Network mismatch against Autograd or CPU for {api}: {exc}") from exc
    spec = spec_from_file_location("calibration_report", folder/"report.py")
    report = module_from_spec(spec)
    spec.loader.exec_module(report)
    study = load(evidence/"neural-vulkan.json")["runs"][0]["cpu"]
    chart = evidence/"calibration.html"
    check(report.render(study) == chart.read_text(), "Network chart mismatch")
    lines.extend(f"PASS calibration report {width} "+digest(chart) for width in (390,1280))
    check(logs["neural.log"] == lines, "Network platform evidence mismatch")


def validate_precision(base, meta, logs, load, digest):
    """Audit the portable comparison, independent inputs and disk checks."""
    import json
    check = verify.check
    version = meta["version"]
    check(version in ("0.1.29", "0.1.30", "0.1.31"), "Precision release not reviewed")
    folder = source.parent / ("precision" if version == "0.1.29" else f"precision_0{version.split('.')[-1]}")
    original = source.parent / "conformance/development/precision"
    evidence = base / "evidence" / version
    fixtures = {
        "reference.json":"6334df8be3c7f16e624c8aad6ea88795f7814aafc806f9a5900ae9905584b89f",
        "reference.py":"e04c5dcd4dd27d15a4577e8b7fa126da956083668921d89951ddcd4e666dd2a8",
    }
    for name, sha in fixtures.items():
        check(digest(folder/name) == digest(original/name) == sha, "Precision independent input changed")
    names = sorted([*fixtures, "README.md", "verify_precision.py", "render.py", "report.py"])
    lines = [digest(folder/name)+f"  examples/{folder.name}/"+name for name in names]
    lines.append("27 exact and high-precision controls 1.14.0 1.3.0")
    lines.extend(sha+"  "+name for name,sha in fixtures.items())
    check(digest(folder/"verify_precision.py") == {
        "0.1.29": "2a035f37707f4e44de56cf676c81cc200aa0eb015a542acc075aa41ce853f968",
        "0.1.30": "262abc8a2de39611c9d827f191b70f73f8765bb20a558e5ce2fdff9116a5ab0b",
        "0.1.31": "56d233a92569209c32ea27fb93789082b3727edee514bc3ab380bede79da6a8d",
    }[version],
          "Precision verifier changed")
    spec = spec_from_file_location("precision_verifier", folder/"verify_precision.py")
    verifier = module_from_spec(spec)
    spec.loader.exec_module(verifier)
    data = load(evidence/"precision-results.json")
    try:
        check(data["errors"] == verifier.validate(data), "Precision error summary mismatch")
        chart = evidence/"precision.html"
        payload = chart.read_text().split("const [data,cases]=",1)[1].split(";\n",1)[0]
        check(json.loads(payload) == [data, verifier.controls()], "Precision viewer changed")
    except (ArithmeticError, ValueError, TypeError, IndexError, KeyError, AttributeError) as exc:
        raise ValueError(f"Precision study mismatch: {exc}") from exc
    for target in ("x86_64-unknown-linux-gnu", "aarch64-unknown-linux-gnu", "aarch64-apple-darwin",
                   "x86_64-apple-darwin", "x86_64-pc-windows-msvc"):
        binary = next(row.split()[-1] for row in logs["arrays.log"] if row.startswith(target+" PASS 47 array scripts"))
        if target == "x86_64-unknown-linux-gnu":
            check(data["binary"] == binary, "Precision binary mismatch")
        lines.append(target+" PASS precision 27 controls at 40 and 80 digits, 27 rejections, recovery and legacy division "+binary)
    lines.extend(f"PASS precision browser {width} 54 cases "+digest(chart) for width in (390,1280))
    check(logs["precision.log"] == lines, "Precision platform or reference mismatch")


def validate_domains(base, meta, logs, load, digest):
    """Bind the reference, full interval sets, substitutions and five builds."""
    import json
    check = verify.check
    version = meta["version"]
    check(version in ("0.1.30", "0.1.31"), "Domain release not reviewed")
    folder = source.parent / ("domains" if version == "0.1.30" else "domains_031")
    original = source.parent / "conformance/development/domains"
    evidence = base / "evidence" / version
    fixtures = {
        "reference.json":"c654a69910d6e52862db292d999a8ffb1a133001c3ddc7b6ce939675cb062083",
        "reference.py":"a6f8d3a5850681fcf7b153488c3e73a2022c639409aeda86417b72cf96f67ff6",
    }
    for name, sha in fixtures.items():
        local = "domains.json" if name == "reference.json" else name
        check(digest(folder/local) == digest(original/name) == sha, "Domain independent input changed")
    names = ["README.md", "domains.json", "reference.py", "render.py", "report.py", "verify_domains.py"]
    lines = [digest(folder/name)+f"  examples/{folder.name}/"+name for name in names]
    lines.extend(["13 rational cases, 12 assumption cases, 5 systems with SymPy 1.14.0"] * 2)
    lines.extend(sha+"  "+name for name,sha in fixtures.items())
    check(digest(folder/"verify_domains.py") == {
        "0.1.30": "86d8572053898c3a781d30166e2860c109e8ce86360b102b15caf4f0de8be0d6",
        "0.1.31": "7a058800d7079b07eb08a8c8b98ef01a42dcc391650308d587a996ef4a1da6fa",
    }[version],
          "Domain verifier changed")
    spec = spec_from_file_location("domain_verifier", folder/"verify_domains.py")
    verifier = module_from_spec(spec)
    spec.loader.exec_module(verifier)
    data = load(evidence/"domains-results.json")
    try:
        verifier.validate(data)
        cases = list(verifier.controls())
        for key, expr, ref in cases:
            row = data["results"][key]
            if "denominator" in ref:
                # Check denominator zeros even outside the assumed interval.
                holes = {
                    "identity":["0"], "cancelled-root":["1"], "simple-hole":["1"],
                    "double-hole":["2"], "strict":["-2"], "closed-zero":["-2"],
                    "sign-change":["0"], "positive":["2"], "multiple-exclusions":["-1","1"],
                    "rational-cut":["-4/3"], "window":["1"],
                }
                check(row["excluded"] == [[x,x,True,True] for x in holes.get(key,[])],
                      "Domain missing original singularity")
        chart = evidence/"domains.html"
        payload = chart.read_text().split("const [data,cases]=",1)[1].split(";\n",1)[0]
        check(json.loads(payload) == [data,[list(case) for case in cases]], "Domain viewer changed")
    except (ArithmeticError, ValueError, TypeError, IndexError, KeyError, AttributeError) as exc:
        raise ValueError(f"Domain study mismatch: {exc}") from exc
    for target in ("x86_64-unknown-linux-gnu", "aarch64-unknown-linux-gnu", "aarch64-apple-darwin",
                   "x86_64-apple-darwin", "x86_64-pc-windows-msvc"):
        binary = next(row.split()[-1] for row in logs["arrays.log"] if row.startswith(target+" PASS 47 array scripts"))
        if target == "x86_64-unknown-linux-gnu":
            check(data["binary"] == binary, "Domain binary mismatch")
        lines.append(target+" PASS domains 30 controls, 16 rejections and recovery "+binary)
    lines.extend(f"PASS domains browser {width} 30 cases "+digest(chart) for width in (390,1280))
    check(logs["domains.log"] == lines, "Domain platform evidence mismatch")


def validate_integrals(base, meta, logs, load, digest):
    """Require replayable evidence even though the kernel comparison has no credit."""
    import json
    check = verify.check
    version = meta["version"]
    check(version == "0.1.31", "Integral release not reviewed")
    folder = source.parent / "integrals"
    original = source.parent / "conformance/development/conditional"
    evidence = base / "evidence" / version
    names = ["README.md", "check_wolfram.py", "pulse.json", "pulse.wls", "reference.py",
             "render.py", "report.py", "test_export.py", "verify_integrals.py"]
    lines = [digest(folder/name)+"  examples/integrals/"+name for name in names]
    check(digest(folder/"pulse.json") == digest(original/"reference.json") ==
          "b2d3dd836f22b0ecd84e2aa10d8c036af2b27a4bcc4ddb7df7733dff3719c548", "Integral controls changed")
    check(digest(folder/"verify_integrals.py") == "63e655a7792b8d461349826bd32d510fd54e15e7abd8483df7146200a592da8e", "Integral verifier changed")
    spec = spec_from_file_location("integral_verifier", folder/"verify_integrals.py")
    verifier = module_from_spec(spec)
    spec.loader.exec_module(verifier)
    data = load(evidence/"integral-results.json")
    chart = evidence/"integrals.html"
    try:
        verifier.validate(data)
        cases = [list(c) for c in verifier.controls()] + [[k,v,None] for k,v in verifier.EXTRA.items()]
        payload = chart.read_text().split("const [data,cases]=",1)[1].split(";\n",1)[0]
        check(json.loads(payload) == [data,cases], "Integral viewer changed")
    except (ArithmeticError, ValueError, TypeError, IndexError, KeyError, AttributeError) as exc:
        raise ValueError(f"Integral study mismatch: {exc}") from exc
    for target in ("x86_64-unknown-linux-gnu", "aarch64-unknown-linux-gnu", "aarch64-apple-darwin",
                   "x86_64-apple-darwin", "x86_64-pc-windows-msvc"):
        binary = next(row.split()[-1] for row in logs["arrays.log"] if row.startswith(target+" PASS 47 array scripts"))
        if target == "x86_64-unknown-linux-gnu":
            check(data["binary"] == binary, "Integral binary mismatch")
        lines.append(target+" PASS integrals 38 replays, 12 unsupported inputs and 9 altered records "+binary)
    lines.extend(f"PASS integrals browser {width} 38 CLI downloads "+digest(chart) for width in (390,1280))
    check(logs["integrals.log"] == lines, "Integral platform evidence mismatch")

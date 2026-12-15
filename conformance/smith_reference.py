"""Replay the Studio Smith projection study against exact rational controls."""
import csv
from fractions import Fraction as F
import math
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "examples/conformance/development/smith"
PINS = {
    "reference.py": "427f955e629a29968062847f6d5331012562bb48ba3c55df5faef36583af59c1",
    "smith.json": "cb5e713c0ad5508e10ca4b2f28da2f657355b63345b783a418961bc6a23e5b4f",
    "validate.mjs": "8b26020b0d527a2414d268644d4ccb66bc93892ce5286ba9e8640d6762adbe4e",
    "smith-power.jm": "871271bf960674a0e3b3c791c24b490026a20823cd1eb67ac079cb6c77097c3d",
}
WASM = "9e605a06118283d1ec616b936d91347916d44fb4abe7882b953915659e3f7547"
WEB = "bf502d9c9aeeb29fc609312212f00c6f48f18385"
RUST = "121c8e89d14619d29c71ca79cafb280e04135a14"
ID = "studio-" + WEB[:12]
LABELS = {"smith-offline.log": "Offline replay", "smith-kernel.log": "Rust and WebAssembly", "smith-browser.log": "Linked views",
          "smith-site.log": "Live files", "smith-390.csv": "Phone CSV", "smith-1350.csv": "Desktop CSV",
          "smith-390.json": "Phone inverses", "smith-1350.json": "Desktop inverses"}
HEAD = ("sample,frequency_hz,incident_w,real,imaginary,radius,net_min_w,net_w,net_max_w,"
        "x,y,z,center_hz,span_hz,scale_w,s0,s1,s2,s3,s4").split(",")


def check(ok, label):
    if not ok:
        raise ValueError("Smith study mismatch in " + label)


def close(actual, expected):
    check(len(actual) == len(expected) and all(
        type(a) in (int, float) and math.isclose(a, float(b), rel_tol=2e-13, abs_tol=2e-13)
        for a, b in zip(actual, expected)), "coordinates or power bounds")


def validate_sample(packet, raw, reference):
    check(len(raw) == 10 and raw[0] == HEAD, "CSV header or length")
    check(len(packet["boundary"]) == 192 and all(abs(x-.05) < 1e-4 for x in packet["boundary"]),
          "unit circle scaling")
    rows = packet["rows"]
    check(len(rows) == len(packet["decoded"]) == len(reference["rows"]) == 9, "sample count")
    for i, (row, sample, back) in enumerate(zip(rows, reference["rows"], packet["decoded"])):
        check([float(x) for x in raw[i+1]] == row, "downloaded CSV")
        g = list(map(F, sample["gamma"]))
        hz, w = sample["mhz"]*10**6, F(sample["incident_mw"], 1000)
        # Studio normalizes to the actual extent (701–999 MHz) and peak
        # power. The fixed-scale forward control uses a 150 MHz half-span.
        x = [*g, F(hz-850000000, 149000000), w*10]
        q = sum(t*t for t in x)
        lifted = [2*t/(1+q) for t in x] + [(1-q)/(1+q)]
        close(row, [i+1, hz, w, *g, F(sample["radius"]),
                    *(F(p)/1000 for p in sample["net_mw"]), *map(F, sample["sphere"]),
                    850000000, 149000000, F(1, 10), *lifted])
        close(back, x)
        close([back[2]*row[13]+row[12], back[3]*row[14]], [hz, w])
    check(len(packet["inverses"]) == len(reference["vectors"]) == 28, "inverse count")
    for actual, expected in zip(packet["inverses"], reference["vectors"]):
        close(actual, list(map(F, expected["input"])))


def check_studio(base, load, digest):
    manifest = load(base/"smith.json")
    check(manifest["web"] == WEB and manifest["rust"] == RUST and manifest["wasm"] == WASM,
          "kernel provenance")
    check(manifest["scope"] == digest(base/"scope-v1.json"), "scope")
    check(set(manifest["files"]) == set(LABELS), "evidence inventory")
    for name, sha in PINS.items():
        check(digest(SOURCE/name) == sha, name)
    evidence = base/"evidence"/ID
    for name, sha in manifest["files"].items():
        check(digest(evidence/name) == sha, name)
    kernel = (evidence/"smith-kernel.log").read_text().splitlines()
    for line in ("WASM "+WASM, PINS["smith.json"]+"  smith.json", PINS["smith-power.jm"]+"  smith-power.jm",
                 "PASS 9 Smith spheres, 9 frequency/power lifts and 28 general lifts",
                 "PASS 28 inverses, 9 signed power intervals, 9 four-coordinate recoveries, 11 rejections, 3 warm sessions",
                 "Rust "+RUST, "2389 passed, 0 failed, 1 ignored"):
        check(kernel.count(line) == 1, line)
    check(digest(SOURCE/"studio.txt") == digest(evidence/"smith-offline.log"), "offline replay")
    offline = (evidence/"smith-offline.log").read_text().splitlines()
    check(offline[:2] == ["0c0263dc3f437c847e5b9edd49a56da0c8f843dec88c35a4e4ef314af01b4b27  kernel.mjs",
                          WASM+"  jmax_wasm_bg.wasm"] and offline[2:6] == kernel[-4:],
          "published module replay")
    site = (evidence/"smith-site.log").read_text().splitlines()
    check(len(site) == 53 and site[-1] == "52 of 52 matched" and all(x.startswith("PASS ") for x in site[:-1]),
          "production assets")
    for name in ("jmax_wasm_bg.wasm", f"jmax_wasm_bg.{WASM[:12]}.wasm"):
        check("PASS "+WASM+" https://charlot-lang.dev/wasm/"+name in site, name)
    browser = (evidence/"smith-browser.log").read_text().splitlines()
    check(browser[0] == "Studio "+WEB, "Studio revision")
    ref = load(SOURCE/"smith.json")
    for width in (390, 1350):
        file = f"smith-{width}"
        check(f"PASS {file}.csv · 9 samples × 20 fields" in offline, "offline fields")
        for target in ("candidate", "live"):
            label = target+" PASS Smith 10 projections, 9 disk bounds, linked markers, SVG and CSV inverse replay, 28 vectors "
            check(browser.count(label+str(width)) == 1, "browser actions")
            for ext in (".csv", ".json"):
                name = file+ext
                check(target+" "+manifest["files"][name]+"  "+name in browser, "download evidence")
        try:
            with (evidence/(file+".csv")).open(newline="") as source:
                validate_sample(load(evidence/(file+".json")), list(csv.reader(source)), ref)
        except (ArithmeticError, ValueError, TypeError, KeyError, IndexError) as e:
            raise ValueError(f"Smith replay failed at {width}: {e}") from e
    for target in ("candidate", "live"):
        for line in ("JMax browser PASS", "Kernel URL revision PASS 6573e9b7780731e405c9",
                     "147 checks passed"):
            check(target+" "+line in browser, target+" suite")
    return manifest

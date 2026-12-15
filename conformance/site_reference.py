"""Verify Studio site planning against the saved study and independent numerical replay."""
import importlib.util
import xml.etree.ElementTree as ET
from pathlib import Path

WEB = "ae2007af1ab8256a7e83b8fbc80308d92b9c423d"
RUST = "e172a971ee977563ff1e0ce596810c27c9c33cde"
WASM = "dfc7cb4f48b4e9822c93dae4f8b50859e57fd2bf8374832858f9d26a543aca19"
SOURCE = Path(__file__).resolve().parents[1]/"examples/conformance/development/site"
ID = "studio-" + WEB[:12]
LABELS = {"site-kernel.log": "Terrain and service", "site-browser.log": "Study replay",
          "site-production.log": "Studio files", "site-390.geojson": "GIS layer",
          "site-1350.svg": "East map", "site-390-result.json": "Service estimates",
          "site-1350.jm": "Clearance script"}
SOURCES = {"corridor.json", "terrain.py", "verify.py", "gis.py", "kernel-check.mjs", "site.mjs", "run.mjs"}
SUFFIXES = (".geojson", ".svg", ".jm", "-result.json", ".png")


def check(ok, label):
    if not ok:
        raise ValueError("Site study mismatch in " + label)


def check_map(s, r, layer):
    check(layer["type"] == "FeatureCollection" and layer["terrain"] == s["terrain"]
          and layer["transport_min"] == r["transport_min"], "provenance")
    features = layer["features"]
    check(len(features) == 27 and all(f["type"] == "Feature" for f in features), "features")

    def pos(t):
        return [t["lon"], t["lat"]]

    def point(p, f, kind):
        check(f["geometry"] == {"type":"Point", "coordinates":pos(p)}
              and f["properties"]["kind"] == kind and f["properties"]["name"] == p["name"], kind)

    for i, t in enumerate(s["targets"]):
        point(t, features[i], "marker")
    for i, g in enumerate(s["gateways"]):
        start = 6+7*i
        point(g, features[start], "gateway")
        row = r["gateways"][i]
        for j, item in enumerate(row["links"]):
            f = features[start+j+1]
            check(f["geometry"] == {"type":"LineString", "coordinates":[pos(g), pos(s["targets"][j])]}, "route")
            props = f["properties"]
            check(props["gateway"] == g["name"] and props["kind"] == "path"
                  and props["eligible"] == (not row["blocks"] and item["meets_target"]), "eligibility")
            check(all(props[k] == v for k, v in (item|item["link"]).items() if k != "link"), "radio layer")


def check_studio(base, load, digest):
    m = load(base/"site.json")
    check(m["web"] == WEB and m["rust"] == RUST and m["wasm"] == WASM, "revision")
    check(m["scope"] == digest(base/"scope-v1.json"), "scope")
    check(m["sources"] == {k:digest(SOURCE/k) for k in SOURCES}, "sources")
    check(digest(SOURCE/"verify.py") == "b51a31f7387a81847d20b004c657e5c48c5d32f46dde110828ac3474face799f" and digest(SOURCE/"corridor.json") == "dc8d16fd866592f19bf251ecd8e34cca0773ddf2b84726caea4eb4721d1e3635", "baseline")
    spec = importlib.util.spec_from_file_location("site_model", SOURCE/"verify.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    s = load(SOURCE/"corridor.json")
    evidence = base/"evidence"/ID
    files = {"site-kernel.log", "site-browser.log", "site-production.log"}
    kernel = (evidence/"site-kernel.log").read_text().splitlines()
    for line in ("WASM "+WASM, "Rust "+RUST, "2399 passed, 0 failed, 1 ignored",
                 "PASS 18 profiles, 5473 terrain samples, 10080 service minutes and three installations",
                 "PASS service and installation controls", "PASS exported JMax script 151 clearances",
                 "PASS GDAL 3.10.3 EPSG:4326 27 features, 18 geodesic distances"):
        check(line in kernel, line)
    live = (evidence/"site-production.log").read_text().splitlines()
    check(live[-1] == f"{len(live)-1} of {len(live)-1} matched" and
          f"PASS {WASM} https://charlot-lang.dev/wasm/jmax_wasm_bg.wasm" in live
          and any(line.endswith(" https://charlot-lang.dev/studio/") for line in live), "live files")
    log = (evidence/"site-browser.log").read_text().splitlines()
    check("Studio "+WEB in log and "Candidate and production · 153 passing checks each" in log, "browser")
    for width in (390, 1350):
        stem = "site-"+str(width)
        check("PASS site, terrain, transport, installation, maps and clearance script "+str(width) in log, "replay")
        files.update(stem+suffix for suffix in SUFFIXES)
        result = load(evidence/(stem+"-result.json"))
        mod.replay(s, result)
        check_map(s, result, load(evidence/(stem+".geojson")))
        root = ET.parse(evidence/(stem+".svg")).getroot()
        check(root.findtext("{*}title") == "Asheville river corridor · East" and
              len(root.findall("{*}circle")) == 6, "SVG")
    check(m["files"] == {k:digest(evidence/k) for k in files} and set(LABELS) <= files, "inventory")
    for suffix in SUFFIXES[:-1]:
        check(m["files"]["site-390"+suffix] == m["files"]["site-1350"+suffix], "desktop and phone")
    return m

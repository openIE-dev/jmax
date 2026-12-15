"""Validate the Studio M03 field controls and replayed camera projections."""
import base64
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET

WEB = "2829d61573628e0bd00f273adebdffc5ecd3ac5d"
RUST = "e9a6effcfa5e9a1e3bef8bf3b40b4ca14e71dcf5"
WASM = "c3eb7bc604690f8b6c9a667a338aee30df7c0c0cd201fa7eefed84b4186aecae"
SOURCE = Path(__file__).resolve().parents[1]/"examples/conformance/development/fields"
ID = "studio-" + WEB[:12]
LABELS = {"fields-kernel.log": "Temperature and velocity", "fields-browser.log": "Field replay",
          "fields-site.log": "Studio files", "fields-390-results.json": "Phone picks",
          "fields-1350-results.json": "Desktop picks", "fields-390-camera.json": "Saved camera",
          "fields-1350-slice.svg": "Clipped slice", "fields-1350-volume.png": "Volume",
          "fields-390-vectors.png": "Vectors", "fields-1350-surface.png": "Surface"}


def check(condition, name):
    if not condition:
        raise ValueError("Field study mismatch in " + name)


def check_projection(svg, camera):
    # Recompute the nonuniform clipped slice from the physical coordinates.
    root = ET.parse(svg).getroot()
    check(root.get("viewBox") == "0 0 960 680", "viewport")
    check(json.loads(root.findtext("{*}metadata")) == camera, "camera metadata")
    check(root.findtext("{*}desc") == "Slice · X 2 m, Y 3 m, Z 4 m · 303 K", "position")
    labels = [el.text for el in root.findall("{*}text")]
    check("X 0–2 m    ·    Y 0–3 m    ·    Z 0–4 m" in labels and "Scalar · K" in labels, "units")
    raster = root.find("{*}image").get("href").removeprefix("data:image/png;base64,")
    raw = base64.b64decode(raster, validate=True)
    check(raw.startswith(b"\x89PNG\r\n\x1a\n") and int.from_bytes(raw[16:20], "big") == 1920
          and int.from_bytes(raw[20:24], "big") == 1360, "depth buffer")
    points = [node for node in root.findall("{*}circle") if node.get("data-index")]
    check([int(p.get("data-index")) for p in points] == [4, 3, 10, 9], "back to front order")
    check([p.get("data-selected") for p in root.findall("{*}circle") if p.get("data-selected")] == ["10"],
          "selected sample")
    az, el = map(math.radians, (camera["yaw"], camera["pitch"]))
    scale = min(960*.69, 680*.77)*camera["zoom"]/5
    for p in points:
        i = int(p.get("data-index"))
        x, y, z = [0, 2, 5][i % 3]-2.5, 1.5, 4*(i//6)-2
        right = math.cos(az)*x + math.sin(az)*y
        side = math.sin(az)*x - math.cos(az)*y
        top = math.cos(el)*z - math.sin(el)*side
        depth = (math.cos(el)*side + math.sin(el)*z)/5
        for name, target in (("cx", 480+scale*right), ("cy", 340-scale*top), ("data-depth", depth)):
            check(abs(float(p.get(name))-target) < 1e-8, "projected " + name)


def check_studio(base, load, digest):
    manifest = load(base/"fields.json")
    check(manifest["web"] == WEB and manifest["rust"] == RUST and manifest["wasm"] == WASM, "revision")
    check(manifest["scope"] == digest(base/"scope-v1.json"), "scope")
    sources = {"grid.jm", "thermal.jm", "kernel-check.mjs", "fields.mjs", "field-model.js", "field-volume.js", "run.mjs"}
    check(set(manifest["sources"]) == sources, "source inventory")
    for name in sources:
        check(digest(SOURCE/name) == manifest["sources"][name], name)
    evidence = base/"evidence"/ID
    files = {"fields-kernel.log", "fields-browser.log", "fields-site.log"}
    kernel = (evidence/"fields-kernel.log").read_text().splitlines()
    for line in ("WASM "+WASM, "Rust "+RUST, "2394 passed, 0 failed, 1 ignored",
                 "PASS 12 temperatures, 36 vector components, six slice heights, metre and centimetre equivalence",
                 "PASS 8 invalid field definitions rejected"):
        check(line in kernel, line)
    error, = [s for s in kernel if s.startswith("PASS 5525 temperatures and 16575 components, max error ")]
    check(0 <= float(error.split()[-1]) < 2e-12, "plume")
    site = (evidence/"fields-site.log").read_text().splitlines()
    check(site[-1] == f"{len(site)-1} of {len(site)-1} matched" and
          any(s == f"PASS {WASM} https://charlot-lang.dev/wasm/jmax_wasm_bg.wasm" for s in site)
          and any(s.endswith(" https://charlot-lang.dev/studio/") for s in site), "live files")
    log = (evidence/"fields-browser.log").read_text().splitlines()
    check("Studio "+WEB in log and "JMax browser PASS" in log, "live tests")
    hashes = set()
    for width in (390, 1350):
        check(f"PASS fields, clipping, front pick, three slices and fresh camera replay {width}" in log, "replay")
        prefix = f"fields-{width}-"
        files.update(prefix+name for name in ("results.json", "slice.svg", "camera.json", "volume.png",
                                               "surface.png", "slice.png", "vectors.png", "replay.png"))
        r = load(evidence/(prefix+"results.json"))
        check(r["width"] == width and r["engine"], "browser width")
        check(r["corner"] == "309 K   ·   (3, -5, 4) m/s" and r["origin"] == "290 K   ·   (0, 0, 0) m/s"
              and r["front"] == "312 K   ·   (0, -5, 4) m/s", "velocity or front pick")
        check(r["slices"] == [[2,5,8,11], [3,4,5,9,10,11], [6,7,8,9,10,11]], "slice selection")
        check(abs(r["spacing"]-.4) < 1e-9 and r["voxel"] == [13,6,7], "spacing or volume pick")
        for view in ("Volume", "Surface", "Slice"):
            record = r["modes"][view]
            check(10 < record["hot"] < record["filled"] and record["filled"] > 1000, view)
        check(r["modes"]["Vectors"]["arrows"] > 100, "vectors")
        path = evidence/(prefix+"camera.json")
        camera = load(path)
        check(camera == {"schema":"jmax.field.v1", "grid":"ddd6d652", "mode":"Slice", "axis":1,
                         "selection":[1,1,1], "clip":[[0,1],[0,1],[0,1]], "yaw":-37, "pitch":41,
                         "zoom":1.2, "pan":[0,0]}, "camera")
        svg = evidence/(prefix+"slice.svg")
        check_projection(svg, camera)
        check(r["camera"] == digest(path) and r["svg"] == digest(svg), "download hashes")
        hashes.add((r["camera"],r["svg"]))
    check(len(hashes) == 1, "deterministic export")
    check(set(manifest["files"]) == files and set(LABELS) <= files, "file inventory")
    for name in files:
        check(digest(evidence/name) == manifest["files"][name], name)
    return manifest

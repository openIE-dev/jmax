"""Recheck M05 from the deployed chart, measured windows and original exports."""
import math
from pathlib import Path
import xml.etree.ElementTree as ET

WEB = "a9926c07471466b8dd2f059940f54671167acb6d"
RUST = "121c8e89d14619d29c71ca79cafb280e04135a14"
WASM = "9e605a06118283d1ec616b936d91347916d44fb4abe7882b953915659e3f7547"
ID = "studio-" + WEB[:12]
SOURCE = Path(__file__).resolve().parents[1]/"examples/conformance/development/million"
LABELS = {"publication-browser.log": "Browser and export checks", "publication-site.log": "Live files",
          "publication-390-measure.json": "Phone measurements", "publication-1350-measure.json": "Desktop measurements",
          "publication-1350-full.svg": "Full SVG", "publication-390-zoom.pdf": "Detail PDF",
          "publication-390-units.png": "Multi-series PNG"}
WINDOWS = [(0, 999999), (501115, 501359), (501238, 501482), (501115, 501359),
           (973079, 973323), (0, 999999), (0, 999999)]


def check(ok, field):
    if not ok:
        raise ValueError("Publication study mismatch in " + field)


def signal(i):
    return math.cos(i/16000) + 3*math.exp(-abs(i-501237))


def check_capture(record, width):
    check(record['width'] == width and record['height'] == (844 if width == 390 else 944), 'viewport')
    check(record['engine'] and record['heap']['totalSize'] >= record['heap']['usedSize'] > 0, 'heap')
    check(record['readyMs'] > 0 and len(record['zoomMs']) == 6 and
          all(0 < ms < math.inf for ms in record['zoomMs']), 'timings')
    check([(w['first'], w['last']) for w in record['windows']] == WINDOWS, 'navigation')
    for w in record['windows']:
        first, last = w['first'], w['last']
        if first == 0:
            lo, hi = 955044, 501237  # Exhaustive reference sweep in measure.mjs
        else:
            samples = range(first, last+1)
            lo, hi = min(samples, key=signal), max(samples, key=signal)
        check(w['lo'] == lo and w['hi'] == hi, 'selection')
        check(2 <= w['vertices'] <= min(4*width, last-first+1), 'vertex count')
        for name, target in [('low', lo), ('high', hi)]:
            check(first <= w[name] <= last and abs(signal(w[name])-signal(target)) < 1e-6, 'extrema')


def check_figure(prefix, kind):
    root = ET.parse(prefix.with_suffix('.svg')).getroot()
    lines = root.findall('{*}polyline')
    labels = [t.text for t in root.findall('{*}text')]
    check(root.findtext('{*}desc') and root.find('{*}rect').get('fill') == '#ffffff', 'description')
    check(prefix.with_suffix('.pdf').read_bytes().startswith(b'%PDF-'), 'PDF')
    png = prefix.with_suffix('.png').read_bytes()
    height = 2250 if kind == 'units' else 2160
    check(png.startswith(b'\x89PNG\r\n\x1a\n') and int.from_bytes(png[16:20], 'big') == 3600 and
          int.from_bytes(png[20:24], 'big') == height, 'PNG')
    points = [tuple(map(float, p.split(','))) for p in lines[-1].get('points').split()]
    if kind == 'units':
        check(len(lines) == 2 and {'a (V)', 'b (V)', 'Time (s)', 'Voltage'} <= set(labels), 'units')
        check(len(points) == 5 and points[1][0] == points[2][0] and points[1][1] < points[2][1], 'repeated x')
        return
    first, last = WINDOWS[kind == 'zoom']
    check({str(first), str(last), 'Sample', 'Amplitude', 'Transient capture'} <= set(labels), 'axes')
    check(len(lines) == 1 and len(points) >= 245, 'trace')
    xs = [round(first + (x-119)*(last-first)/1019) for x, _ in points]
    check(xs[0] == first and xs[-1] == last and all(a < b for a, b in zip(xs, xs[1:])), 'ordering')
    check(501237 in xs and (955044 in xs if not first else xs == list(range(first, last+1))), 'transient')
    minimum = signal(955044 if first == 0 else first)
    for i, (x, y) in zip(xs, points):
        check(abs(x-(119+1019*(i-first)/(last-first))) < 1e-7 and
              abs(y-(613-489*(signal(i)-minimum)/(signal(501237)-minimum))) < 1e-7, 'sample geometry')


def check_studio(base, load, digest):
    manifest = load(base/'publication.json')
    check(manifest['web'] == WEB and manifest['rust'] == RUST and manifest['wasm'] == WASM, 'revision')
    check(manifest['scope'] == digest(base/'scope-v1.json'), 'scope')
    folder = base/'evidence'/ID
    sources = {'signal.jm', 'measure.mjs', 'kernel.txt', 'publication.mjs', 'check-figures.py', 'trace-data.js', 'run.mjs'}
    check(set(manifest['sources']) == sources, 'source inventory')
    for name in sources:
        check(manifest['sources'][name] == digest(SOURCE/name), name)
    inventory = set(LABELS)
    log = (folder/'publication-browser.log').read_text().splitlines()
    check('Mac15,14 274877906944 bytes' in log and 'Independent replay on https://charlot-lang.dev/studio/?example=transient' in log, 'browser host')
    site = (folder/'publication-site.log').read_text().splitlines()
    check(site[-1] == f'{len(site)-1} of {len(site)-1} matched' and len(site) > 10 and
          any(line.startswith('PASS '+WASM+' ') for line in site) and
          any(line.endswith(' https://charlot-lang.dev/studio/') for line in site), 'deployment')
    for width in (390, 1350):
        check_capture(load(folder/f'publication-{width}-measure.json'), width)
        check(f'PASS publication million samples, linked table, extrema and three exports {width}' in log, 'browser')
        for kind in ('full', 'zoom', 'units'):
            stem = f'publication-{width}-{kind}'
            inventory.update(stem+'.'+ext for ext in ('svg', 'pdf', 'png'))
            check(any(line.startswith('Verified physical exports '+stem+' ') for line in log), 'rendering')
            check_figure(folder/stem, kind)
    check(set(manifest['files']) == inventory, 'evidence inventory')
    for name in inventory:
        check(digest(folder/name) == manifest['files'][name], name)
    return manifest

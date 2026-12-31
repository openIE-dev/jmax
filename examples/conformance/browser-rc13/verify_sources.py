"""Verify every newly replayed block against its recorded text before running the drivers."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import re

root = Path(__file__).resolve().parents[3]
evidence = root/'conformance/evidence'
def rows(name):
    with (evidence/name/'catalog.csv').open() as file:
        return list(csv.DictReader(file))

count = 0
for old, new in zip(rows('release-rc13'), rows('browser-rc13'), strict=True):
    if old == new:
        continue
    path = root/new['document']
    forms = list(re.finditer(r"^ {0,3}(\x60{3,}|~{3,})([^\n]*)\n(.*?)^ {0,3}\1[ \t]*$", path.read_text(), re.M|re.S))
    body = forms[int(new['block'])-1][3]
    if sha256(body.encode()).hexdigest() != old['sha256']:
        raise ValueError(f"Changed block {new['document']} #{new['block']}")
    count += 1
if count != 23:
    raise ValueError('Unexpected workflow count')
project = root/'examples/project'
pins = json.loads((project/'engine.json').read_text())
for name, source in [('engine.mjs', 'jmax_wasm.js'), ('jmax_wasm_bg.wasm','jmax_wasm_bg.wasm')]:
    if sha256((project/'runtime'/name).read_bytes()).hexdigest() != pins[source]:
        raise ValueError(source)
print('PASS 23 pinned blocks and station runtime')

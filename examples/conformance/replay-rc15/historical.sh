#!/bin/bash
# From an empty work directory with public examples and archived inputs.
set -euo pipefail
root=$PWD
(
  cd iteration
  sha256sum jmax_wasm.js jmax_wasm_bg.wasm
  cp jmax_wasm.js kernel.mjs
  node methods-wasm.mjs
  node iterate-wasm.mjs
  echo PASS iteration
)
current=$(realpath "$1")
corrected=$(realpath "$2")
science=$(realpath "$3")
python3 -B - "$current" "$corrected" "$science" <<'PY'
from pathlib import Path
import hashlib, json, sys
pins = json.loads(Path('conformance/evidence/inventory-v1/manifest.json').read_text())['engines']
extra = json.loads(Path('examples/conformance/science-v1/linux-x86_64.json').read_text())['sha256']
def check(p,expected):
    if hashlib.sha256(Path(p).read_bytes()).hexdigest()!=expected: raise ValueError(p)
for level,exe in zip(['release','corrected'],sys.argv[1:3]):
    check(exe,pins[level+'-linux'])
    check('inputs/'+level+'.mjs',pins[level+'-bindings'])
    check('inputs/'+level+'.wasm',pins[level+'-web'])
check(sys.argv[3],extra['native'])
check('inputs/corrected.mjs',extra['bindings'])
check('inputs/science.wasm',extra['wasm'])
print('PASS pins')
PY
for name in release corrected;do
  mkdir -p "$root/$name/result"
  cd "$root/$name"
  cp -R "$root/examples/conformance/inventory-v1" suite
  cp "$root/inputs/$name.mjs" kernel.mjs
  cp "$root/inputs/$name.wasm" jmax_wasm_bg.wasm
  python3 -B suite/controls.py
  if [ "$name" = release ];then
    python3 -B suite/interfaces.py "$current"
    python3 -B suite/native.py "$current"
  else
    python3 -B suite/native.py "$corrected"
  fi
  node suite/browser.mjs
  if [ "$name" = corrected ];then
    python3 -B suite/regression.py "$corrected"
    node suite/guard.mjs
  fi
  python3 -B - "$name" <<'PY'
import json,sys
from pathlib import Path
expected=Path('../conformance/evidence/inventory-v1')
name=sys.argv[1]
for key in ['controls','native','browser']+(['regression'] if name=='corrected' else ['interfaces']):
    fn=key+'.json'
    old=('next-' if name=='corrected' and key in ['native','browser'] else '')+fn
    if json.loads((Path('result')/fn).read_text())!=json.loads((expected/old).read_text()):
        raise ValueError((name,old))
    print(name,old,'matched')
PY
  echo PASS "$name"
done
cd "$root/examples/conformance/science-v1"
python3 -B run.py ../../../conformance/evidence/inventory-v1/controls.json "$science" "$root/inputs/corrected.mjs" "$root/inputs/science.wasm" replay.json
cmp linux-x86_64.json replay.json
sha256sum replay.json
echo PASS science

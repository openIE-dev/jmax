set -eu
python3 -B validate.py
python3 -B boundary.py ready.py
root=$PWD
cd examples/conformance/survival-v1
node replay.mjs "$root/loader.mjs" "$root/survival.wasm" "$root/conformance/evidence/inventory-v1/controls.json" cases.json > "$root/results/browser.json"
ref=$root/studies
python3 -B verify.py --native "$root/results/native.json" --browser "$root/results/browser.json" --Julia "$ref/julia.txt" --Octave "$ref/octave.txt" --R "$ref/r.txt" --MATLAB "$ref/matlab.txt"

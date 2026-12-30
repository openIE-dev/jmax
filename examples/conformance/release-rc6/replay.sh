#!/usr/bin/env bash
# Run from a disposable checkout with explicit trusted binaries and browser engine.
set -eu
exe=$1
stable=$2
migrate=$3
lean=$4
module=$5
wasm=$6
out=$7
mkdir "$out"
p=examples/conformance
q=$p/release-rc6
base=conformance/evidence/notebook-rc5
test "$("$exe" --version)" = 'jmax 0.1.34-rc.6'
test "$("$stable" --version)" = 'jmax 0.1.33'
sh "$q/adapt.sh"
python3 -B examples/qualification/replay6.py "$exe" --migrate "$migrate" --output "$out/suites.json"
python3 -B "$q/compat.py" "$stable" "$exe" >"$out/api.json"
python3 -B "$q/examples.py" "$exe" >"$out/examples.json"
python3 -B "$q/limits.py" "$exe"
python3 -B "$q/history.py" "$exe"
for script in "$p"/{continuity-rc5/permissions,isolation-v1/grants,mcp-limits-v1/check,limits-v1/check,check-boundaries,check-ivp,check-constrained}.py "$base"/{record,wide,cli_guide}.py; do
 echo "Replaying $script"
 python3 -B "$script" "$exe" >"$out/$(basename "$(dirname "$script")")-$(basename "$script" .py).txt"
done
python3 -B "$p/limits-v1/limits.py" "$exe" "$module" "$wasm" >"$out/cross.json"
python3 -B "$p/manual-v1/replay.py" "$exe" "$lean" "$out/manual"
echo "PASS release replay"

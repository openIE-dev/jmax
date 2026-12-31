#!/bin/sh
set -eu
root=$(cd "$(dirname "$0")/../../project" && pwd)
dir=$(mktemp -d)
trap 'rm -rf "$dir"' EXIT
cd "$dir"
cp -R "$root"/. .
rm -f engine.mjs jmax_wasm_bg.wasm
python3 check.py
node install.mjs
node check.mjs
node run.mjs station.jmds > result.csv
node run.mjs station.jmdp events > transitions.csv
node run.mjs station.jmds scopes --version Commissioning > commissioning.csv
node run.mjs station.jmdp scopes --set '' > default.csv
node run.mjs station.jmdp script > copy.jmds
node run.mjs copy.jmds project > copy.jmdp
node run.mjs copy.jmdp graph > selected.jmdg
cmp station.jmds copy.jmds
node install.mjs
printf 'changed' >>engine.mjs
if node install.mjs 2>issue; then exit 1; fi
grep -q 'Different engine for jmax_wasm.js' issue
echo 'PASS offline station round trip and altered loader rejection'

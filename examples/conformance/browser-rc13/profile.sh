#!/bin/sh
set -eu
source=$(cd "$(dirname "$0")/../../profiling" && pwd)
dir=$(mktemp -d)
trap 'rm -rf "$dir"' EXIT
cd "$dir"
cp -R "$source"/. .
curl --max-time 60 --retry 2 -fsS https://charlot-lang.dev/wasm/jmax_wasm.js -o kernel.mjs
curl --max-time 60 --retry 2 -fsS https://charlot-lang.dev/wasm/jmax_wasm_bg.wasm -o jmax_wasm_bg.wasm
shasum -a 256 -c - <<'PINS'
0b808a08e31d46df35e6c98497fd20afdd84942dc673eef71b81a6e092fde086  kernel.mjs
9a16131ae2fdb63f1b32fe0e33ffd41b5ebf5c47f74e9a67ceb170a596042670  jmax_wasm_bg.wasm
PINS
node verify.mjs

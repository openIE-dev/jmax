#!/bin/bash
# Use a fresh snapshot. No production data is required.
set -euo pipefail
base=$PWD
exe=$1
export PATH="$(dirname "$exe"):$HOME/.local/bin:$PATH"
mkdir -p receipts
testcase() {
 local name=$1 dir=$2 command=$3
 if (cd "$dir" && bash -ec "$command") >"receipts/$name.log" 2>&1; then
    echo "PASS $name"
 else
    echo "FAIL $name"
    tail -5 "receipts/$name.log"|cut -c1-112
 fi
}
kernel(){
  curl --retry 2 -fsSL "https://charlot-lang.dev/wasm/jmax_wasm.${1:0:12}.js" -o kernel.mjs
  curl --retry 2 -fsSL "https://charlot-lang.dev/wasm/jmax_wasm_bg.${2:0:12}.wasm" -o jmax_wasm_bg.wasm
  printf '%s  kernel.mjs\n%s  jmax_wasm_bg.wasm\n' "$1" "$2"|sha256sum -c -
}
export -f kernel
npm install --no-save --no-audit --no-fund --ignore-scripts playwright@1.65.2
npx playwright install chromium
dev=examples/conformance/development
testcase inventory examples/conformance/inventory-v1 'records=../../../conformance/evidence/inventory-v1;python3 judge.py "$records";python3 check.py "$records"'
testcase stations "$dev/stations" 'docker run --rm --network=none --cap-drop ALL --read-only --tmpfs /tmp:rw,size=128m --cpus 1 --memory 1g -v "$PWD:/work:ro" -w /work jmax-stat-reference:013 Rscript --vanilla reference.R >rerun.txt;diff -u reference.txt rerun.txt;python3 probe.py "$(command -v jmax)"'
testcase debugger "$dev/debugger" 'node run.mjs'
testcase editor "$dev/project-editor" 'node run.mjs'
testcase diagram examples/diagram 'node replay.mjs;for name in solar loop custom;do python3 check.py "$name" "$name-390.csv";python3 check.py "$name" "$name-1350.csv";done'
testcase iq examples/iq 'python3 simulate.py --stream > serial.jsonl; node check.mjs'
testcase million "$dev/million" 'kernel 0c0263dc3f437c847e5b9edd49a56da0c8f843dec88c35a4e4ef314af01b4b27 9e605a06118283d1ec616b936d91347916d44fb4abe7882b953915659e3f7547;node measure.mjs'
testcase figures "$dev/million" 'node run.mjs;uv run --python 3.13 --with pillow==11.3.0 --with pypdf==6.4.0 python check-figures.py'
testcase fields "$dev/fields" 'kernel 189b0e295355600d1780403d52b6cae9a3f72665ba01a59837ab21d831fa3805 c3eb7bc604690f8b6c9a667a338aee30df7c0c0cd201fa7eefed84b4186aecae;node verify.mjs;node kernel-check.mjs;node run.mjs;cmp fields-390-camera.json fields-1350-camera.json;cmp fields-390-slice.svg fields-1350-slice.svg'
testcase assistant "$dev/assistant" 'kernel 0632903f73021bd3a6c2c19f287fcc3237b6a086644e7eec60c6ac42077edf05 29e20bbecd91f6ef281df7acd3d65047b389770bab451bc1dcf53540c290ae50;node check.mjs;python3 verify.py jmax;python3 holdout.py jmax >scored.json;node run.mjs;python3 verify.py jmax study-390.json study-1350.json'

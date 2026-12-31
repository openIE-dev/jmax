#!/bin/sh
set -eu
examples=$(cd "$(dirname "$0")/../.." && pwd)
dir=$(mktemp -d)
trap 'rm -rf "$dir"' EXIT
cd "$dir"
for folder in controller project hybrid; do cp -R "$examples/$folder" .; done
cd hybrid
python3 check.py hybrid hybrid.csv hybrid-events.csv
python3 check.py sampled sampled.csv sampled-events.csv
cd ../controller
node ../project/install.mjs
node test.mjs
mkdir generated
node generate.mjs ../hybrid/sampled.jmdg generated/sampled
node generate.mjs coincident.jmdg generated/coincident
sh run.sh
python3 check.py --run generated
echo PASS hybrid traces and generated Rust controllers

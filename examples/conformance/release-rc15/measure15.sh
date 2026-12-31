#!/bin/bash
set -euo pipefail
old="$1"
exe="$2"
for cpu in 9 8; do
  JMAX_BENCH_CPU=$cpu python3 -B interactive.py "$old" "$exe" performance || test -s interactive.json
  mv interactive.json "current$cpu.json"
done
python3 -B tail.py "$old" "$exe" 9
mv tail.json idle.json
python3 -B placement14.py >selected
JMAX_BENCH_CPU=$(cat selected) python3 -B interactive.py "$old" "$exe" performance || test -s interactive.json
python3 -B contend.py "$old" "$exe" 9
echo PASS measurements

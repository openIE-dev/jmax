#!/bin/sh
set -eu
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cd examples
(cd conformance/development/range-sums && python3 -B ../../performance/gate.py raw.json > "$work/replay.json" && cmp report.json "$work/replay.json")
echo PASS range-sums
(cd stations && Rscript --vanilla reference.R > "$work/measured.txt" && diff -u reference.txt "$work/measured.txt")
echo PASS stations
mkdir "$work/seasonal"
cp conformance/development/seasonal/*.R "$work/seasonal"/
(cd "$work/seasonal" && Rscript --vanilla simulate.R && Rscript --vanilla reference.R >fresh.txt)
cmp conformance/development/seasonal/receiver.csv "$work/seasonal"/receiver.csv
head -2 "$work/seasonal"/fresh.txt
cmp conformance/development/seasonal/reference.txt "$work/seasonal"/fresh.txt
echo PASS seasonal

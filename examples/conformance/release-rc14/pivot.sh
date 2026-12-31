#!/bin/bash
set -euo pipefail
root=$PWD
cd examples/stations
grep -F 'let summary = pivot(joined, "station", "band", "mw", "mean")' stations.jm
"$1" run stations.jm
echo PASS pivot
cd "$root/examples/conformance/offline-linux"
cc -Wall -Werror controls.c -o controls
python3 -B test_offline.py "$1" ./controls
echo PASS offline-linux

#!/usr/bin/env bash
set -eu
exe="$PWD/jmax"
test "$(sha256sum "$exe" | cut -d" " -f1)" = bf69a30369b0a3e48941a75b6e12f4fe9d526c1b5bc34ce6b1c3f3b8580be534
python3 -B sessions-v1/observer/check.py "$exe" sessions-v1/observer/control.jmnb > science.json
python3 -B engineer-v1/review.py "$exe" engineer-v1/reference.jmnb > marker.json
(cd examples/conformance/rf-window-v1 && python3 -B compare.py --jmax "$exe" --matlab ../../../rf.csv) > rf.json
wc -c science.json marker.json rf.json

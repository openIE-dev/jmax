#!/usr/bin/env bash
set -eu
exe="$PWD/jmax"
test "$(sha256sum "$exe" | cut -d" " -f1)" = 26b3e08bae39688c164ec507674ed0a8648e41f23758ef007c0d53a2db5b7fb2
python3 -B sessions-v1/observer/check.py "$exe" sessions-v1/observer/control.jmnb > science.json
python3 -B engineer-v1/review.py "$exe" engineer-v1/reference.jmnb > marker.json
(cd examples/conformance/rf-window-v1 && python3 -B compare.py --jmax "$exe" --matlab ../../../rf.csv) > rf.json
wc -c science.json marker.json rf.json

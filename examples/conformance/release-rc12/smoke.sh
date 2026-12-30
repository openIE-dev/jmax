#!/usr/bin/env bash
# Use a disposable public checkout. Keep absolute paths to the CLI, Lean and viewer inputs.
set -euo pipefail
exe=$1
lean=$2
viewer=$3
q=examples/conformance/release-rc12
older=examples/conformance/commands-rc6
work=$(mktemp -d)
echo "Reports in $work/results"
mkdir "$work/pkg"
cp "$viewer"/{jmax_viz_web.js,jmax_viz_web_bg.wasm} "$work/pkg/"
cp "$older"/{cases.py,viewer.sha256} "$work/"
cp examples/conformance/{glm,lm}-example.json examples/learning/ridge.json "$work/"
cp "$q"/{exercise.py,boundaries.py,surface.json,protocol.py,stream_grants.py} "$work/"
(cd "$work/pkg" && shasum -a 256 -c ../viewer.sha256)
for directory in docs examples conformance; do ln -s "$PWD/$directory" "$work/$directory"; done
cd "$work"
python3 -B boundaries.py "$exe" surface.json > boundaries.json
python3 -B protocol.py "$exe" surface.json > protocol.json
python3 -B stream_grants.py "$exe" > stream_grants.json
python3 -B exercise.py "$exe" "$lean" results

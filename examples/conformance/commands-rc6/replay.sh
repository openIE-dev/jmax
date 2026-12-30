#!/usr/bin/env bash
# Run in the public checkout. Supply the trusted executable and the matching viewer directory.
set -euo pipefail
exe=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
viewer=$(cd "$2" && pwd)
q=examples/conformance/commands-rc6
tmp=$(mktemp -d)
mkdir "$tmp/pkg"
cp "$viewer"/{jmax_viz_web.js,jmax_viz_web_bg.wasm} "$tmp/pkg/"
cp "$q"/{cases.py,viewer.sha256} "$tmp/"
cp examples/conformance/{glm,lm}-example.json examples/learning/ridge.json "$tmp/"
(cd "$tmp/pkg" && shasum -a 256 -c ../viewer.sha256 >&2)
echo "Disposable viewer and fixture directory: $tmp" >&2
python3 -B "$tmp/cases.py" "$exe"

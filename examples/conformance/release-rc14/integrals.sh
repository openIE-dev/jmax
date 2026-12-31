#!/bin/bash
set -eu
cd examples/integrals
curl -fsSL --retry 3 https://github.com/openIE-dev/jmax/releases/download/v0.1.31/jmax-0.1.31-x86_64-unknown-linux-gnu.tar.gz -o release.tgz
echo 'b6fb1089ba2d2bff4bb4f1937a70b59f873da207c95893ada5dd941bdc067820  release.tgz' | sha256sum -c -
tar xzf release.tgz
exe=$(find "$PWD" -name jmax -type f|head -1)
python3 verify_integrals.py "$exe" --save integral-results.json
python3 render.py "$CHROMIUM_PATH" "$exe"
echo PASS integrals

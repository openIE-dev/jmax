#!/bin/bash
set -euo pipefail
cd examples/conformance
for v in 0.1.32 0.1.33; do
  mkdir -p "$v"
  for name in SHA256SUMS "jmax_${v}_amd64.deb"; do
    curl -fsSL --retry 2 "https://github.com/openIE-dev/jmax/releases/download/v$v/$name" -o "$v/$name"
  done
done
cp ../../jmax-0.1.33-x86_64-unknown-linux-gnu.tar.gz 0.1.33/
bash check-linux.sh
echo PASS distros

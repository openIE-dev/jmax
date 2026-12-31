#!/bin/bash
set -euo pipefail
cd examples/conformance
curl -fsSL --retry 2 "https://github.com/openIE-dev/jmax/releases/download/v0.1.13/jmax-0.1.13-x86_64-unknown-linux-gnu.tar.gz" -o old.tgz
echo '9517b62e16f92ed8ea70f5cbda15f72eda5f9fb63055c3b03a78df4f138359d6  old.tgz'|sha256sum -c -
mkdir -p historical
tar -xzf old.tgz -C historical
export PATH="$(dirname "$(realpath "$(find historical -name jmax -type f|head -1)")"):$LEAN_HOME/bin:$PATH"
python3 check-lean.py "$(command -v jmax)" proof.json
sha256sum proof.json
bash check-offline.sh "$(command -v jmax)" "$LEAN_HOME" ./check-lean.py
sha256sum proof.json
echo PASS proof

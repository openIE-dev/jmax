#!/bin/bash
set -euo pipefail
cd examples/conformance/development/stations
curl -fsSL --retry 3 https://github.com/openIE-dev/jmax/releases/download/v0.1.20/jmax-0.1.20-x86_64-unknown-linux-gnu.tar.gz -o base.tar.gz
echo 'e86d69ab38974a1f3b6bb8d87a1257d5c222efdd392158cd640da8cd5acaf566  base.tar.gz' | sha256sum -c -
tar xzf base.tar.gz
docker run --rm --network=none --cap-drop ALL --read-only --tmpfs /tmp:rw,size=128m --cpus 1 --memory 1g -v "$PWD:/work:ro" -w /work jmax-stat-reference:013 Rscript --vanilla reference.R >rerun.txt
diff -u reference.txt rerun.txt
python3 probe.py "$(find "$PWD" -name jmax -type f|head -1)"
echo PASS stations

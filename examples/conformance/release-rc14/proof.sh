#!/bin/bash
set -euo pipefail
JMAX=$1
LEAN=$2
cd certified
cargo build --release --locked
checker="$CARGO_TARGET_DIR/release/jmax-certify"
"$checker" issue "$JMAX" "$LEAN" power.jmnb power-proof
"$checker" verify "$JMAX" "$LEAN" power.jmnb power-proof
python3 verify.py "$checker" "$JMAX" "$LEAN"
python3 - <<'PY'
from pathlib import Path
import json, re
parts=re.findall(r'(?ms)^```text\n(.*?)^```',Path('README.md').read_text())
assert len(parts)==3
doc={'schema':'jmax.notebook.v1','cells':[dict(type='code',source=s.strip()) for s in parts]}
Path('tutorial.jmnb').write_text(json.dumps(doc))
PY
"$checker" issue "$JMAX" "$LEAN" tutorial.jmnb tutorial-proof
"$checker" verify "$JMAX" "$LEAN" tutorial.jmnb tutorial-proof
echo PASS tutorial
cd ../window-v1
python3 -B replay.py "$JMAX" "$checker" "$LEAN" > result.json
echo PASS window

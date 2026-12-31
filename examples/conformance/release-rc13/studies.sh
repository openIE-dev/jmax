#!/usr/bin/env bash
# Run from clean examples/conformance/development copies on two Linux hosts.
# Provide JMAX 0.1.33, LEAN 4.36.0 and an absolute CARGO_TARGET_DIR.
set -euo pipefail
test "$("$JMAX" --version)" = "jmax 0.1.33"
cd parallel
cargo build --release --locked
runner="$CARGO_TARGET_DIR/release/jmax-batch"
case "$1" in
  start)
    "$runner" "$JMAX" radio.jmnb 128 128 6 ./run >solution.json
    python3 -B verify.py "$runner" "$JMAX"
    python3 -B transfer.py start "$runner" "$JMAX" ./migration
    cargo run --release --locked -- "$JMAX" radio.jmnb 128 128 6 ./replay >replay.json
    cmp solution.json replay.json
    cd ../certified
    cargo build --release --locked
    checker="$CARGO_TARGET_DIR/release/jmax-certify"
    "$checker" issue "$JMAX" "$LEAN" power.jmnb power-proof
    "$checker" verify "$JMAX" "$LEAN" power.jmnb power-proof
    python3 -B verify.py "$checker" "$JMAX" "$LEAN"
    ;;
  resume)
    # Copy parallel/{solution.json,migration} from the first machine first.
    python3 -B transfer.py resume "$runner" "$JMAX" ./migration >resumed.json
    python3 -B - <<'PY'
import json
from pathlib import Path
first = json.loads(Path("solution.json").read_text())
other = json.loads(Path("resumed.json").read_text())
if other["result"] != first:
    raise ValueError("The resumed batch disagrees with the clean run")
print("Identical. Reused", other["reused"])
PY
    ;;
  *) exit 2;;
esac

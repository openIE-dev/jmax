#!/bin/bash
set -euo pipefail
JMAX=$(realpath "$1")
export PATH="$HOME/.local/bin:$PATH"
cd examples/conformance/recovery-rc2
npm install --no-save --ignore-scripts --no-audit --no-fund playwright@1.65.2
npx playwright install chromium
python3 -B regress.py "$JMAX" > native.json
python3 -B regress.py --inputs > inputs.json
node replay.mjs > browser.json
python3 -B regress.py --browser browser.json
sha256sum native.json inputs.json browser.json
echo PASS recovery

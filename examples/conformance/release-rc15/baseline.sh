#!/bin/bash
set -euo pipefail
python3 -B examples/conformance/baseline.py "$1" frame-a 8 > frame-a.json
echo PASS baseline

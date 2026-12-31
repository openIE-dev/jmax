#!/bin/bash
set -eu
cd examples/conformance/development/streaming
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
python3 stream.py "$d/small" --rows 8192
python3 stream.py "$d/full"
python3 -B - "$d" <<'PY'
import json, sys
from pathlib import Path
for size in ('small','full'):
    a = json.loads(Path(size+'.json').read_text())
    b = json.loads((Path(sys.argv[1])/size/'reference.json').read_text())
    del a['sqlite'], b['sqlite']
    assert a==b and len(a['expected'])==5 and __debug__
print('PASS streaming')
PY

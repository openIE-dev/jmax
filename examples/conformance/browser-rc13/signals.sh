#!/bin/sh
set -eu
exe=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
dir=$(mktemp -d)
trap 'rm -rf "$dir"' EXIT
cp -R "$(dirname "$0")/../../signal-processing"/. "$dir/"
cd "$dir"
check() { uv run --with scipy==1.18.1 --with numpy==2.5.5 python check.py "$exe"; }
check
python3 - <<'PY'
from pathlib import Path
import json,re
p=Path('filters.jmnb')
data=json.loads(p.read_text())
source,=re.findall(r'```text\n(let filtered = .*?)\n```',Path('README.md').read_text())
last=data["cells"][-1]
last["source"],n=re.subn(r'let filtered\s*=\s*convolve\(up,\s*interp\)',source,last["source"])
if n != 1: raise ValueError('expected a single convolution')
p.write_text(json.dumps(data))
PY
check
echo PASS built-in and manual convolution

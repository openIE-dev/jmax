#!/usr/bin/env bash
set -eu
case "$1" in /*) exe=$1;; *) exe="$PWD/$1";; esac
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cp -R examples/conformance/development/migration "$work/study"
cd "$work/study"
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$work/target}"
cargo build --release --locked
tool="$CARGO_TARGET_DIR/release/jmax-migrate"
"$tool" matlab cases/matlab/recover.m >report.json
"$tool" r cases/r/slope.R cases/r/data.json >regression.json
python3 -B - <<'PY'
from pathlib import Path
import json
for src,dst in [('report.json','recovered.jm'),('regression.json','model.json')]:
    Path(dst).write_text(json.loads(Path(src).read_text())["target"]["artifact"]+"\n")
PY
"$exe" run recovered.jm >direct
"$exe" --isolate --input recovered.jm -- run recovered.jm >isolated
cmp direct isolated
"$exe" lm model.json >model.out
"$exe" --isolate --input model.json -- lm model.json >model.iso
cmp model.out model.iso
"$tool" octave cases/octave/ceiling.m >octave.json
"$tool" julia cases/julia/deadline >julia.json
"$tool" wolfram cases/wolfram/rms.wl >wolfram.json
rejected=0
"$tool" matlab cases/matlab/reject.m >bad.json || rejected=$?
test "$rejected" = 1
python3 -B - <<'PY'
from pathlib import Path
import json,hashlib
reports={name:json.loads(Path(name+'.json').read_text()) for name in ['report','regression','octave','julia','wolfram','bad']}
assert all(reports[name]['target']['artifact'] for name in reports if name!='bad')
assert not reports['bad'].get('target') and reports['bad']['unsupported']
print(json.dumps({name:hashlib.sha256(Path(name).read_bytes()).hexdigest() for name in
                  ['direct','model.out']+[r+'.json' for r in reports]},indent=2))
PY
cat direct model.out

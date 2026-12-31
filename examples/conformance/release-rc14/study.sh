#!/bin/bash
# Qualification kit uses the original pinned signer and clean output names.
set -euo pipefail
root=$PWD
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
cd "$d"
platform=linux-x86_64
if [ "$(uname)" = Darwin ];then platform=darwin-arm64;fi
files=https://github.com/openIE-dev/jmax/releases/download/qualification-0.1.34-rc.5
name=jmax-study-kit-0.1.34-rc.5-$platform.tar
for f in SHA256SUMS SHA256SUMS.sig "$name";do
  curl --retry 3 --max-time 120 -fsSL "$files/$f" -o "$f"
done
curl --retry 3 -fsSL https://raw.githubusercontent.com/openIE-dev/jmax/9c1ecf8e98ce53c835d7900ef32e8d6781971a66/conformance/evidence/notebook-rc2/allowed_signers -o pinned
cmp pinned "$root/allowed_signers"
ssh-keygen -Y verify -f pinned -I jmax-build -n jmax-build -s SHA256SUMS.sig <SHA256SUMS
grep -Fx "$(shasum -a 256 "$name")" SHA256SUMS
tar xf "$name"
cd jmax-study-kit
python3 -B examples/qualification/run.py --output report.json
echo PASS qualification
rf=examples/conformance/rf-window-v1
cp "$rf/fixture.s1p" device.s1p
for path in "$rf/fixture.s1p" device.s1p;do
  python3 -B "$rf/sweep.py" "$path" --jmax ./bin/jmax --ohms 15 --tolerance-ohms 0.5 --return-loss-db 10 > sweep.json
  python3 -c 'import json;assert json.load(open("sweep.json"))["common_observed_hz"]'
done
echo PASS sweeps
./bin/jmax-migrate julia examples/conformance/development/migration/cases/julia/deadline
echo PASS migration

#!/usr/bin/env bash
# From a clean directory containing the release downloads and a previously pinned key.
set -euo pipefail
key=$1
stable=$2
drivers=$3
ssh-keygen -Y verify -I jmax-build -n jmax-build -f "$key" -s SHA256SUMS.sig <SHA256SUMS
files=(jmax-0.1.34-rc.12-*.tar)
test "${#files[@]}" = 1
for file in install.py "${files[0]}"; do
  grep -Fx "$(shasum -a 256 "$file")" SHA256SUMS
done
home=$(mktemp -d)
trap 'rm -rf "$home"' EXIT
export HOME="$home"
exe="$home/.local/share/jmax-preview/jmax"
python3 -B install.py install "${files[0]}"
test "$("$exe" --version)" = 'jmax 0.1.34-rc.12'
python3 -B "$drivers/notebook_limits.py" "$exe"
python3 -B "$drivers/privacy.py" "$exe" "$drivers/surface.json"
python3 -B "$drivers/meter.py" "$exe"
python3 -B "$drivers/job.py" "$exe" "$drivers/surface.json"
python3 -B "$drivers/payload.py" "$exe" "$drivers/surface.json"
python3 -B "$drivers/device_limits.py" "$exe"
python3 -B "$drivers/protocol.py" "$exe" "$drivers/surface.json"
python3 -B "$drivers/install_examples.py" "$exe" "$drivers/install.md"
python3 -B install.py rollback "$stable"
test "$("$exe" --version)" = 'jmax 0.1.33'
echo "PASS verified release downloads, installer, accounting, isolation and rollback"

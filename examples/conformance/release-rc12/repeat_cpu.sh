#!/usr/bin/env bash
# Start with a verified preview. Save each raw CPU reading with its public result.
set -euo pipefail
exe=${1:?Supply the verified Apple silicon binary}
test "$("$exe" --version)" = 'jmax 0.1.34-rc.12'
shasum -a 256 "$exe" | cut -d' ' -f1
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
for i in {1..30};do
  SUBSTRATE_ENERGY_DEBUG=1 "$exe" energy --cpu-seconds 2 2>"$tmp"
  grep 'CPU Energy' "$tmp"
done

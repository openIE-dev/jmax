#!/bin/bash
# Run in a disposable Apple silicon checkout. Never publish to a remote registry.
set -euo pipefail
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
cp -R examples/composition "$scratch/"
cd "$scratch"
mkdir bin
fetch() {
  curl -fsSL --retry 3 --max-time 90 "https://github.com/openIE-dev/jmax/releases/download/$1/$2" -o archive
  echo "$3  archive" | shasum -a 256 -c -
  leaf=$(tar tzf archive | grep -E "(^|/)$4$")
  tar xOf archive "$leaf" >"bin/$4"
  chmod 700 "bin/$4"
}
fetch pkg-v0.2.0 jmax-pkg-0.2.0-macos-aarch64.tar.gz 15d3c4ea9cfbc80d62457d8fd7752a7acb7a40f5128fcdee8e129137e02a9e0b jmax-pkg
fetch v0.1.16 jmax-0.1.16-aarch64-apple-darwin.tar.gz 791a47b2b258e3c65f20497e36ab97f81c01a550169f2c05858d75784308d094 jmax
export PATH="$scratch/bin:$PATH" JULIA_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
cd composition
python3 -B check.py "$(command -v jmax-pkg)" "$(command -v jmax)" export
python3 -B compare.py export measurements
cat measurements/summary.csv
echo PASS composition

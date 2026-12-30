#!/usr/bin/env bash
# Run in a fresh copy of examples, once on Linux and once on Mac.
set -euo pipefail
export JULIA_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
if [ "$(uname)" = Linux ];then
  pkg=jmax-0.1.31-x86_64-unknown-linux-gnu.tar.gz
  (cd in;grep -F "  $pkg" ../archives.sha256 | sha256sum -c -)
  tar xf "in/$pkg" -C in
  exe=$(find "$PWD/in" -type f -name jmax |head -1)
  cd examples/arrays
  "$exe" run bands.jm
  python3 -B verify_031.py "$exe" --save report.json
  python3 -B verify_writes_031.py "$exe" --save updates.json
  sha256sum report.json updates.json
  echo PASS arrays
else
  (cd examples/arrays
   julia --startup-file=no reference.jl > rerun.csv
   python3 compare_reference.py reference.csv rerun.csv
   julia --startup-file=no updates.jl > rerun.txt
   octave-cli -qf --no-history updates.m >> rerun.txt
   python3 compare_reference.py updates.txt rerun.txt
   echo PASS references)
  if [ "$#" -eq 0 ];then exit 0;fi
  exe=$1
  shasum -a 256 "$exe" |cut -d' ' -f1
  cd examples/continuity
  "$exe" notebook paired.jmnb --fresh --json >paired.json
  python3 -B study.py tasks.csv > site.jmnb
  "$exe" notebook site.jmnb --fresh --json >site.json
  python3 -B check.py "$exe"
  python3 -B recovery.py synthetic.csv > cohort.jmnb
  "$exe" notebook cohort.jmnb --fresh --json >cohort.json
  python3 -B check_recovery.py "$exe"
  shasum -a 256 paired.json site.json cohort.json
  echo PASS continuity
fi

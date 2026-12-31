#!/bin/bash
# Copy fixtures to clean working directories before any script writes a result.
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
exe=$1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
cp -R "$root"/{learning,project,modem,solar,integrals} "$d/"
cp -R "$root"/conformance/development/{inference,interchange,neural,conditional,datasets} "$d/"
cd "$d"
check() {
  name=$1
  shift
  if bash -ec "$1" >"$d/$name.log" 2>&1; then
    echo "PASS $name"
  else
    echo "FAIL $name"
    tail -4 "$d/$name.log" |cut -c1-130
  fi
}
export exe
check models 'cd learning;python3 check.py;node ../project/install.mjs;node check.mjs;node run.mjs ridge.json >report.json;node run.mjs ridge-model.json batch.json >predictions.json'
check modem 'cd modem;uv run --with numpy==2.5.5 python check.py "$exe"'
check inference 'cd inference;python3 resample.py > indices.txt;shasum -a256 indices.txt;Rscript --vanilla reference.R'
check neural 'cd neural;uv run --no-project --python 3.12 --with numpy==2.2.4 --with autograd==1.8.0 python reference.py'
check conditional 'cd conditional;uv run --no-project --python 3.12.15 --with sympy==1.14.0 --with mpmath==1.3.0 python reference.py;python3 test_export.py'
check interchange 'cd interchange;uv run --python 3.12 --with pyarrow==19.0.1 python reference.py reference;uv run --python 3.12 --with pyarrow==19.0.1 python reference.py reference --check-only'
check sklearn 'cd learning;uv run --no-project --python 3.12 --with scikit-learn==1.6.1 --with numpy==2.2.6 --with scipy==1.15.3 python sklearn_compare.py'
check solar 'cd solar;python3 -m venv .venv;.venv/bin/python -m pip install -r requirements.txt;.venv/bin/python check.py "$exe"'
check datasets 'cd datasets;uv venv --python 3.12;uv pip install numpy==2.2.4 scipy==1.15.2 h5py==3.13.0 netCDF4==1.7.2 rdata==1.0.0 pandas==2.2.3;.venv/bin/python dataset.py generate fixture;.venv/bin/python dataset.py check fixture;(cd fixture;Rscript --vanilla ../reference.R --write;octave-cli -qf --no-history ../reference.m --write);.venv/bin/python dataset.py reverse fixture'

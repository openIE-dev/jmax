#!/bin/bash
# Transfer the fixture directory intact from the Linux stage to the Octave stage.
set -eu
cd examples/conformance/development/datasets
export PATH="$HOME/.local/bin:$PATH"
if [ "$1" = linux ];then
  uv venv --python 3.12
  uv pip install numpy==2.2.4 scipy==1.15.2 h5py==3.13.0 netCDF4==1.7.2 rdata==1.0.0 pandas==2.2.3
  .venv/bin/python dataset.py generate fixture
  .venv/bin/python dataset.py check fixture
  docker run --rm --network=none --read-only --cap-drop ALL --user "$(id -u):$(id -g)" -v "$PWD:/work:ro" -v "$PWD/fixture:/work/fixture" -w /work/fixture --tmpfs /tmp:rw,size=128m --memory 1g --cpus 1 jmax-stat-reference:013 Rscript --vanilla ../reference.R --write
  echo PASS R
else
  (cd fixture && octave-cli -qf --no-history ../reference.m --write)
  uv venv --python 3.12
  uv pip install numpy==2.2.4 scipy==1.15.2 h5py==3.13.0 netCDF4==1.7.2 rdata==1.0.0 pandas==2.2.3
  .venv/bin/python dataset.py reverse fixture
  echo PASS datasets
fi

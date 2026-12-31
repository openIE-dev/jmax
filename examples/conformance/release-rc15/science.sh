#!/bin/bash
set -euo pipefail
exe=$(realpath "$1")
"$exe" --version
shasum -a256 "$exe"|cut -c1-64
export OPENBLAS_NUM_THREADS=1 JULIA_NUM_THREADS=1
cd examples/conformance
if [ "$(uname)" = Darwin ];then
  julia --version
  julia --startup-file=no compare-julia.jl "$exe"
  julia --startup-file=no compare-spectrum.jl "$exe"
  uv run --python 3.12 --with mpmath==1.3.0 python compare-complex.py "$exe"
  echo PASS julia
else
  d=$(mktemp -d)
  trap 'rm -rf "$d"' EXIT
  for tool in Rscript octave-cli;do
    cat > "$d/$tool" <<'WRAP'
#!/bin/bash
exec docker run --rm -i --read-only --tmpfs /tmp:rw,size=128m --network none --cap-drop ALL --cpus=1 --memory=1g jmax-stat-reference:013 "$(basename "$0")" "$@"
WRAP
    chmod 700 "$d/$tool"
  done
  PATH="$d:$PATH" python3 -B compare-references.py "$exe"
  echo PASS stats
fi

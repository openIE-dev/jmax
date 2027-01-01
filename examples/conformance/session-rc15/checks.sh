set -eu
export JMAX="$1"
cmp cuda.json expected.json
python3 -B examples/conformance/development/accelerators/check.py cuda.json
sha256sum cuda.json
(
cd examples/conformance/rf-window-v1
python3 -B compare.py --jmax "$JMAX" > fresh.json
python3 -B -m unittest test_compare test_sweep
echo PASS rf-synthetic
)
(
cd examples/hybrid
python3 -B check.py hybrid hybrid.csv hybrid-events.csv
python3 -B check.py sampled sampled.csv sampled-events.csv --grid octave.csv
echo PASS hybrid-analytic
)
(
cd examples/conformance/development/conditional
python3 -B test_export.py
uv run --no-project --python 3.12.15 --with sympy==1.14.0 --with mpmath==1.3.0 python reference.py
echo 'b2d3dd836f22b0ecd84e2aa10d8c036af2b27a4bcc4ddb7df7733dff3719c548  reference.json' | sha256sum -c -
echo PASS symbolic-reference
)

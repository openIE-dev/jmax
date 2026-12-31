#!/bin/bash
set -euo pipefail
exe=$(realpath "$1")
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cat > "$tmp/Rscript" <<'R'
#!/bin/bash
exec docker run --rm -i --read-only --tmpfs /tmp:rw,size=128m --network none --cap-drop ALL --cpus=1 --memory=1g jmax-stat-reference:013 Rscript "$@"
R
chmod 700 "$tmp/Rscript"
export PATH="$tmp:$PATH"
cd examples/conformance
"$exe" lm lm-example.json >"$tmp/lm.json"
"$exe" glm glm-example.json >"$tmp/glm.json"
python3 -B compare-lm.py "$exe"
python3 -B compare-glm.py "$exe"
echo PASS regression

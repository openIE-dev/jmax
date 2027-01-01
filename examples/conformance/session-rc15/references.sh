set -eu
root=$PWD
exe=$1
julia=$2
sha256sum "$exe" loader.mjs survival.wasm
mkdir -p results
out=$root/results
cd examples/conformance/survival-v1
python3 -B verify.py
python3 -B report.py > "$out/comparison.html"
python3 -B verify_cohorts.py
python3 -B generate.py "$out"
python3 -B cohorts.py "$out"
controls=../../../conformance/evidence/inventory-v1/controls.json
python3 -B replay.py "$exe" "$controls" cases.json > "$out/native.json"
node replay.mjs "$root/loader.mjs" "$root/survival.wasm" "$controls" cases.json > "$out/browser.json"
python3 -B replay.py "$exe" "$out/cohorts.json" > "$out/linux.json"
node replay.mjs "$root/loader.mjs" "$root/survival.wasm" "$out/cohorts.json" > "$out/web.json"
docker run --pull never --rm --network none --read-only --tmpfs /tmp:rw,exec,size=512m --cpus=2 --memory=3g --user "$(id -u):$(id -g)" -e HOME=/tmp -e OPENBLAS_NUM_THREADS=1 -v "$out:/case:rw" -v "$julia:/opt/julia:ro" -w /case jmax-models-reference:026 sh -ec '
Rscript --version
/opt/julia/bin/julia --version
octave-cli --version|head -1
Rscript --vanilla study.R > r.txt
/opt/julia/bin/julia --startup-file=no study.jl > julia.txt
octave-cli -qf --no-history study.m > octave.txt
Rscript --vanilla cohorts.R > reference.txt'
python3 -B verify.py --native "$out/native.json" --browser "$out/browser.json" --R "$out/r.txt" --Julia "$out/julia.txt" --Octave "$out/octave.txt"
python3 -B verify_cohorts.py "$out/linux.json" "$out/web.json" "$out/reference.txt"
echo PASS survival-open

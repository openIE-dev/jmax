#!/bin/bash
# Run only from a disposable public checkout. No installation into the host.
set -euo pipefail
root=$PWD
get_cli() {
    local tag="0.1.$1" file
    file="jmax-$tag-x86_64-unknown-linux-gnu.tar.gz"
    curl -fsSL --max-time 150 --retry 2 "https://github.com/openIE-dev/jmax/releases/download/v$tag/$file" -o "$file"
    echo "$2  $file" |sha256sum -c -
    tar xzf "$file" --wildcards --to-stdout '*/jmax' >"jmax$1"
    chmod 755 "jmax$1"
    "./jmax$1" --version
}
get_cli 16 91ca059cb182339c5901d403fc4aa8770f497e0add2086b84f7422d3559a67fa
python3 -B examples/conformance/baseline.py ./jmax16 frame-a 8 > frame-a.json
sha256sum frame-a.json
echo PASS baseline
get_cli 32 c8e82386c0305db95adc1d232ca25d15f2b1eaa9227b6cfc88a794dfbe3e7fd0
get_cli 33 a45b901d85c0f7ab108d0be73131fee070cbcceaaa397d26ca3252450a753879
export IMAGE=jmax-stat-reference:013
export julia_home="${JULIA_ROOT:-$root/julia-1.11.9}"
if [ ! -x "$julia_home/bin/julia" ];then
    j=julia-1.11.9-linux-x86_64.tar.gz
    url=https://julialang-s3.julialang.org
    curl -fsSL --max-time 45 --retry 2 "$url/bin/checksums/julia-1.11.9.sha256" -o sums
    curl -fsSL --max-time 300 --retry 2 "$url/bin/linux/x64/1.11/$j" -o "$j"
    grep "  $j$" sums|sha256sum -c -
    tar xzf "$j"
fi
"$julia_home/bin/julia" --version
export JULIA_ROOT=$julia_home
(
 cd examples/conformance/common-v1
 bash run.sh > fresh.json && mv fresh.json raw.json
 python3 -B check.py --generate
 python3 -B check.py
 echo PASS common
)
cd examples/conformance/performance
cp "$root"/jmax{32,33} .
python3 -B test_gate.py
sh run.sh --smoke >smoke.json
sh run.sh >raw.json
python3 -B gate.py raw.json >report.json
echo PASS performance

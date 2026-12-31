#!/bin/bash
set -euo pipefail
out=$PWD
examples=$(cd "$(dirname "$0")/../.." && pwd)
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
mkdir "$d/sdk"
cd "$d"
fetch() {
  curl --max-time 90 --retry 2 -fsSL "https://github.com/openIE-dev/jmax/releases/download/$1/$2" -o bundle
  echo "$3  bundle"|sha256sum -c -
}
fetch sdk-v0.1.0 jmax-sdk-0.1.0-linux-x86_64.tar.gz 5f691b1c6814f39c86cc1b33783ec4e3a8d2e5d9b586254aec60ec0677e45f58
tar -xzf bundle -C sdk
cd "$(dirname "$(find "$d/sdk" -name python -type d|head -1)")"
python3 - <<'PY'
import sys,json,math
from pathlib import Path
sys.path.insert(0,"python")
import jmax as jm
def read(name):
    return json.loads(Path("data",name+".json").read_text(encoding="utf-8"))
with jm.Table(read("solar")) as sites, sites.column("power_W") as power:
    with jm.Array((),[2]) as factor, power*factor as doubled:
        with sites.append("double_W",doubled) as samples:
            with samples.group("站点","double_W") as summary:
                assert summary.columns()[1]["values"] == [192.,60.,6.]
model = jm.learn(read("ridge"))["model"]
assert math.isclose(jm.learn(dict(op="predict",model=model,**read("batch")))["predictions"][0],35.00304964529791,rel_tol=1e-12)
print('PASS SDK')
PY
cd "$d"
cp -R "$examples/conformance/development/inference" inference
cd inference
python3 resample.py > indices.txt
shasum -a 256 indices.txt
docker run --rm --network=none --read-only --cap-drop ALL --user "$(id -u):$(id -g)" -v "$PWD:/work" -w /work --tmpfs /tmp:rw,size=128m --memory 1g --cpus 1 jmax-stat-reference:013 Rscript --vanilla reference.R
echo PASS inference
cd "$d"
for version in 14 15;do
  if [ "$version" = 14 ];then digest=fb6752afd44c0d16414af03ad96ab978a6888934298625bc9d088d3060724972;else digest=41a424330dcd4e060119d08dc4deefdd523a60174649e1dedede1a21b21f6420;fi
  fetch "v0.1.$version" "jmax-0.1.$version-x86_64-unknown-linux-gnu.tar.gz" "$digest"
  tar -xOf bundle "$(tar tzf bundle|grep -E '(^|/)jmax$')" >"v$version";chmod 700 "v$version"
done
python3 "$examples/conformance/compare-shared.py" v14 v15 "$examples/energy/energy.jmnb" >"$out/iteration.txt"
echo PASS iteration

#!/bin/bash
set -euo pipefail
export ARCHIVES="$PWD/verified"
mkdir -p "$ARCHIVES"
export LEAN_ROOT="$HOME/.elan/toolchains/leanprover--lean4---v4.36.0"
tarfile=jmax-0.1.34-rc.3-x86_64-unknown-linux-gnu.tar
curl -fsSL --retry 2 "https://github.com/openIE-dev/jmax/releases/download/notebook-0.1.34-rc.3/$tarfile" -o "$ARCHIVES/$tarfile"
cp jmax-0.1.33-x86_64-unknown-linux-gnu.tar.gz "$ARCHIVES/"
(
  sums=$PWD/conformance/evidence/notebook-rc3/SHA256SUMS
  cd "$ARCHIVES"
  grep "$tarfile$" "$sums"|sha256sum -c -
  echo 'a45b901d85c0f7ab108d0be73131fee070cbcceaaa397d26ca3252450a753879  jmax-0.1.33-x86_64-unknown-linux-gnu.tar.gz'|sha256sum -c -
  tar xf "$tarfile" --strip-components=1 --wildcards '*/jmax'
)
docker run --rm --network none --read-only --cap-drop ALL --security-opt=no-new-privileges \
  --memory=2g --cpus=2 --pids-limit=128 --user 65534:65534 --tmpfs /tmp:rw,exec,nosuid,size=512m \
  -v "$PWD:/study:ro" -v "$ARCHIVES:/dist:ro" -v "$LEAN_ROOT:/lean:ro" \
  -w /study/conformance/evidence/notebook-rc3 "$(head -1 examples/conformance/offline-rc3/result.txt)" sh -ec '
    python3 -B cycle.py /dist /dist
    python3 -B record.py /dist/jmax
    cd /study
    python3 -B examples/conformance/isolation-v1/grants.py /dist/jmax
    python3 -B examples/conformance/manual-v1/replay.py /dist/jmax /lean/bin/lean /tmp/result'
echo PASS archive
